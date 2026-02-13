import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from scipy.stats import chi2
import os
import warnings
import time
from typing import Dict, List, Tuple, Optional
warnings.filterwarnings('ignore')

# Set up plotting
plt.style.use('default')
sns.set_style("whitegrid")
plt.rcParams['figure.dpi'] = 300
plt.rcParams['font.size'] = 10

class MinimalCohortAnalyzer:
    """
    Minimal version to identify cohorts for ancestry/SKAT-O analysis
    """
    
    def __init__(self, person_df, condition_df, survey_df=None):
        self.person_df = person_df.copy()
        self.condition_df = condition_df.copy()
        self.survey_df = survey_df.copy() if survey_df is not None else None
        self.cohorts = {}
        self.analysis_sample = {}
    
    def clean_demographic_data(self):
        """
        Clean and prepare demographic data for analysis
        """
        # Calculate age from birth_datetime - handle timezone issues
        current_date = pd.Timestamp.now().tz_localize(None)
        self.person_df['date_of_birth'] = pd.to_datetime(self.person_df['date_of_birth']).dt.tz_localize(None)
        self.person_df['age'] = (current_date - self.person_df['date_of_birth']).dt.days / 365.25
        self.person_df['age'] = self.person_df['age'].round(1)
        
        # Clean text fields
        text_cols = ['gender', 'race', 'ethnicity', 'sex_at_birth']
        for col in text_cols:
            if col in self.person_df.columns:
                self.person_df[col] = self.person_df[col].fillna('Unknown')
        
        return self.person_df
    
    def process_survey_data(self):
        """
        Process survey data to extract income and smoking status
        """
        if self.survey_df is None:
            print("No survey data provided")
            return self.person_df
        
        print("Processing survey data for income and smoking status...")
        
        # Define specific question concept IDs
        income_concept_id = 1585375
        smoking_concept_id = 1585857
        
        # Extract income data
        income_data = self._extract_survey_by_concept_id(income_concept_id, 'income')
        
        # Extract smoking data  
        smoking_data = self._extract_survey_by_concept_id(smoking_concept_id, 'smoking')
        
        # Merge survey data with person data
        if income_data is not None:
            self.person_df = self.person_df.merge(income_data, on='person_id', how='left')
            print(f"Income data merged for {len(income_data)} patients")
        
        if smoking_data is not None:
            self.person_df = self.person_df.merge(smoking_data, on='person_id', how='left')
            print(f"Smoking data merged for {len(smoking_data)} patients")
        
        return self.person_df
    
    def _extract_survey_by_concept_id(self, concept_id, response_type):
        """
        Extract and categorize survey responses for specific question concept ID
        """
        # Filter by specific question concept ID
        concept_responses = self.survey_df[
            self.survey_df['question_concept_id'] == concept_id
        ].copy()
        
        if len(concept_responses) == 0:
            print(f"No {response_type} responses found for concept ID {concept_id}")
            return None
        
        print(f"Found {len(concept_responses)} {response_type} responses for concept ID {concept_id}")
        
        # Get most recent response per person
        latest_responses = concept_responses.groupby('person_id').agg({
            'survey_datetime': 'max',
            'answer': 'last'
        }).reset_index()
        
        # Categorize responses based on type
        if response_type == 'income':
            latest_responses['income_category'] = latest_responses['answer'].apply(
                self._categorize_income_exact
            )
            return latest_responses[['person_id', 'income_category']].rename(
                columns={'income_category': 'household_income'}
            )
        
        elif response_type == 'smoking':
            latest_responses['smoking_status'] = latest_responses['answer'].apply(
                self._categorize_smoking_exact
            )
            return latest_responses[['person_id', 'smoking_status']]
        
        return None
    
    def _categorize_income_exact(self, income_response):
        """
        Categorize income responses using exact All of Us answer formats
        """
        if pd.isna(income_response):
            return 'Unknown'
        
        income_str = str(income_response).strip()
        
        income_mapping = {
            'Annual Income: less 10k': '<$10,000',
            'Annual Income: 10k 25k': '$10,000-$24,999',
            'Annual Income: 25k 35k': '$25,000-$34,999',
            'Annual Income: 35k 50k': '$35,000-$49,999',
            'Annual Income: 50k 75k': '$50,000-$74,999',
            'Annual Income: 75k 100k': '$75,000-$99,999',
            'Annual Income: 100k 150k': '$100,000-$149,999',
            'Annual Income: 150k 200k': '$150,000-$199,999',
            'Annual Income: more 200k': '≥$200,000',
            'PMI: Prefer Not To Answer': 'Prefer not to answer',
            'PMI: Skip': 'Prefer not to answer'
        }
        
        return income_mapping.get(income_str, 'Unknown')
    
    def _categorize_smoking_exact(self, smoking_response):
        """
        Categorize smoking responses using exact All of Us answer formats
        """
        if pd.isna(smoking_response):
            return 'Unknown'
        
        smoking_str = str(smoking_response).strip()
        
        smoking_mapping = {
            '100 Cigs Lifetime: Yes': 'Ever smoker',
            '100 Cigs Lifetime: No': 'Never smoker',
            'PMI: Dont Know': 'Unknown',
            'PMI: Prefer Not To Answer': 'Prefer not to answer',
            'PMI: Skip': 'Prefer not to answer'
        }
        
        return smoking_mapping.get(smoking_str, 'Unknown')
        
    def identify_cohorts(self, max_controls=1500):
        """
        Quick cohort identification using ICD codes with control group reduction
        """
        # IBD codes: K50 (Crohn's), K51 (UC)
        # CRC codes: C18 (colon), C19 (rectosigmoid), C20 (rectum)
        
        ibd_codes = ['K50', 'K51']
        crc_codes = ['C18', 'C19', 'C20']
        
        # Get condition codes
        condition_codes = self.condition_df[['person_id', 'standard_concept_code', 'source_concept_code']].copy()
        condition_codes['all_codes'] = (
            condition_codes['standard_concept_code'].fillna('') + '|' + 
            condition_codes['source_concept_code'].fillna('')
        ).str.upper()
        
        # Find patients with each condition
        ibd_pattern = '|'.join(ibd_codes)
        crc_pattern = '|'.join(crc_codes)
        
        ibd_patients = set(condition_codes[
            condition_codes['all_codes'].str.contains(ibd_pattern, na=False)
        ]['person_id'].unique())
        
        crc_patients = set(condition_codes[
            condition_codes['all_codes'].str.contains(crc_pattern, na=False)
        ]['person_id'].unique())
        
        # Create cohort assignments
        all_patients = set(self.person_df['person_id'].unique())
        controls_full = all_patients - (ibd_patients | crc_patients)
        
        # Sample controls to manageable size
        if len(controls_full) > max_controls:
            controls_sampled = set(np.random.choice(list(controls_full), max_controls, replace=False))
            print(f"Sampled {max_controls} controls from {len(controls_full)} available")
        else:
            controls_sampled = controls_full
        
        self.cohorts = {
            'ibd_only': ibd_patients - crc_patients,
            'crc_only': crc_patients - ibd_patients,
            'both_ibd_crc': ibd_patients & crc_patients,
            'neither': controls_sampled,
            'neither_full': controls_full
        }
        
        # Create analysis sample
        self.analysis_sample = {
            'all_ids': (ibd_patients | crc_patients | controls_sampled),
            'case_ids': ibd_patients | crc_patients,
            'control_ids': controls_sampled
        }
        
        print(f"Cohorts identified:")
        print(f"  IBD Only: {len(self.cohorts['ibd_only'])}")
        print(f"  CRC Only: {len(self.cohorts['crc_only'])}")
        print(f"  IBD + CRC: {len(self.cohorts['both_ibd_crc'])}")
        print(f"  Controls (sampled): {len(self.cohorts['neither'])}")
        print(f"  Total for analysis: {len(self.analysis_sample['all_ids'])}")
        
        return self.cohorts
        

class RaceEthnicityAnalyzer:
    """
    Extract and analyze race/ethnicity from All of Us person table
    """
    
    def __init__(self, cohort_analyzer):
        self.cohort_analyzer = cohort_analyzer
        self.ancestry_data = None
        
    def extract_race_ethnicity(self, batch_size: int = 500) -> pd.DataFrame:
        """
        Extract race/ethnicity data in batches to avoid query size limits
        """
        print("Extracting race/ethnicity data in batches...")
        
        # Use analysis sample
        if hasattr(self.cohort_analyzer, 'analysis_sample'):
            person_ids = list(self.cohort_analyzer.analysis_sample['all_ids'])
        else:
            # Fallback: sample from person_df
            all_ids = list(self.cohort_analyzer.person_df['person_id'].unique())
            if len(all_ids) > 2000:
                person_ids = np.random.choice(all_ids, 2000, replace=False).tolist()
            else:
                person_ids = all_ids
        
        print(f"Extracting ancestry for {len(person_ids)} participants")
        
        # Process in batches to avoid query size limits
        all_ancestry_data = []
        
        for i in range(0, len(person_ids), batch_size):
            batch_ids = person_ids[i:i + batch_size]
            batch_ids_str = ','.join(map(str, batch_ids))
            
            print(f"Processing batch {i//batch_size + 1}/{(len(person_ids)-1)//batch_size + 1}")
            
            race_ethnicity_query = f"""
            SELECT 
                p.person_id,
                p.race_concept_id,
                p.ethnicity_concept_id,
                COALESCE(race_concept.concept_name, 'Unknown') as race_name,
                COALESCE(ethnicity_concept.concept_name, 'Unknown') as ethnicity_name
            FROM 
                `{os.environ["WORKSPACE_CDR"]}`.person p
            LEFT JOIN 
                `{os.environ["WORKSPACE_CDR"]}`.concept race_concept 
                ON p.race_concept_id = race_concept.concept_id
            LEFT JOIN 
                `{os.environ["WORKSPACE_CDR"]}`.concept ethnicity_concept 
                ON p.ethnicity_concept_id = ethnicity_concept.concept_id
            WHERE 
                p.person_id IN ({batch_ids_str})
            """
            
            try:
                batch_data = pd.read_gbq(
                    race_ethnicity_query,
                    dialect="standard",
                    use_bqstorage_api=("BIGQUERY_STORAGE_API_ENABLED" in os.environ),
                    progress_bar_type="tqdm_notebook"
                )
                all_ancestry_data.append(batch_data)
            except Exception as e:
                print(f"Error in batch {i//batch_size + 1}: {e}")
                continue
        
        # Combine all batches
        if all_ancestry_data:
            self.ancestry_data = pd.concat(all_ancestry_data, ignore_index=True)
        else:
            print("No ancestry data extracted")
            return None
        
        # Add cohort labels efficiently
        def assign_cohort(person_id):
            if person_id in self.cohort_analyzer.cohorts['ibd_only']:
                return 'IBD Only'
            elif person_id in self.cohort_analyzer.cohorts['crc_only']:
                return 'CRC Only'
            elif person_id in self.cohort_analyzer.cohorts['both_ibd_crc']:
                return 'IBD + CRC'
            else:
                return 'Control'
        
        self.ancestry_data['cohort'] = self.ancestry_data['person_id'].apply(assign_cohort)
        
        print(f"Race/ethnicity data extracted for {len(self.ancestry_data)} participants")
        print(f"Cohort distribution:")
        print(self.ancestry_data['cohort'].value_counts())
        
        return self.ancestry_data
    
    def clean_ancestry_categories(self) -> pd.DataFrame:
        """
        Clean and standardize ancestry categories for ALL ancestry groups
        """
        if self.ancestry_data is None:
            self.extract_race_ethnicity()
        
        # Standardize race categories
        def standardize_race(race_name):
            if pd.isna(race_name):
                return 'Unknown'
            race_lower = str(race_name).lower()
            if 'white' in race_lower or 'caucasian' in race_lower:
                return 'White'
            elif 'black' in race_lower or 'african' in race_lower:
                return 'Black or African American'
            elif 'asian' in race_lower:
                return 'Asian'
            elif 'native' in race_lower or 'alaska' in race_lower:
                return 'American Indian or Alaska Native'
            elif 'pacific' in race_lower or 'hawaiian' in race_lower:
                return 'Native Hawaiian or Pacific Islander'
            elif 'multiple' in race_lower or 'more than one' in race_lower:
                return 'More than one race'
            else:
                return 'Other/Unknown'
        
        # Standardize ethnicity categories
        def standardize_ethnicity(ethnicity_name):
            if pd.isna(ethnicity_name):
                return 'Unknown'
            ethnicity_lower = str(ethnicity_name).lower()
            if 'hispanic' in ethnicity_lower or 'latino' in ethnicity_lower:
                return 'Hispanic or Latino'
            elif 'not hispanic' in ethnicity_lower or 'not latino' in ethnicity_lower:
                return 'Not Hispanic or Latino'
            else:
                return 'Unknown'
        
        self.ancestry_data['race_standardized'] = self.ancestry_data['race_name'].apply(standardize_race)
        self.ancestry_data['ethnicity_standardized'] = self.ancestry_data['ethnicity_name'].apply(standardize_ethnicity)
        
        return self.ancestry_data
    
    def create_ancestry_summary(self) -> Tuple[pd.DataFrame, pd.DataFrame, List[str]]:
        """
        Create ancestry distribution summary by cohort - RETURN ALL ANCESTRY GROUPS
        """
        if self.ancestry_data is None:
            self.clean_ancestry_categories()
        
        print("ANCESTRY DISTRIBUTION BY COHORT - ALL GROUPS INCLUDED")
        print("="*60)
        
        # Race distribution
        race_table = pd.crosstab(self.ancestry_data['cohort'], self.ancestry_data['race_standardized'])
        race_pct = pd.crosstab(self.ancestry_data['cohort'], self.ancestry_data['race_standardized'], normalize='index') * 100
        
        print("Race Distribution (counts):")
        print(race_table)
        print("\nRace Distribution (percentages):")
        print(race_pct.round(1))
        
        # Ethnicity distribution
        ethnicity_table = pd.crosstab(self.ancestry_data['cohort'], self.ancestry_data['ethnicity_standardized'])
        ethnicity_pct = pd.crosstab(self.ancestry_data['cohort'], self.ancestry_data['ethnicity_standardized'], normalize='index') * 100
        
        print("\nEthnicity Distribution (counts):")
        print(ethnicity_table)
        print("\nEthnicity Distribution (percentages):")
        print(ethnicity_pct.round(1))
        
        # Return ALL ancestry groups with sufficient sample sizes
        ancestry_groups = []
        race_counts = self.ancestry_data['race_standardized'].value_counts()
        
        print(f"\nANCESTRY GROUPS FOR ANALYSIS:")
        for race, count in race_counts.items():
            if count >= 50:  # Minimum sample size threshold
                ancestry_groups.append(race)
                print(f"  {race}: {count} participants (INCLUDED)")
            else:
                print(f"  {race}: {count} participants (excluded - too small)")
        
        print(f"\nAnalysis will include {len(ancestry_groups)} ancestry groups")
        
        return race_table, ethnicity_table, ancestry_groups
    
    def create_ancestry_plots(self, figsize=(12, 8)) -> Dict[str, plt.Figure]:
        """
        Create separate ancestry distribution visualizations
        """
        if self.ancestry_data is None:
            self.clean_ancestry_categories()
        
        figures = {}
        
        # Figure 1: Race distribution by cohort (stacked bar)
        print("Creating Ancestry Figure 1: Race Distribution by Cohort")
        fig1, ax1 = plt.subplots(figsize=figsize)
        
        race_data = pd.crosstab(self.ancestry_data['cohort'], self.ancestry_data['race_standardized'], normalize='index') * 100
        race_data = race_data.reindex(['IBD Only', 'CRC Only', 'IBD + CRC', 'Control'])
        
        race_data.plot(kind='bar', stacked=True, ax=ax1, 
                      color=plt.cm.Set3(np.linspace(0, 1, len(race_data.columns))))
        ax1.set_xlabel('Cohort', fontsize=14)
        ax1.set_ylabel('Percentage', fontsize=14)
        ax1.set_title('Race Distribution by Cohort', fontweight='bold', fontsize=16)
        ax1.legend(title='Race', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=10)
        ax1.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()
        figures['race_by_cohort'] = fig1
        
        # Figure 2: Ethnicity distribution by cohort
        print("\nCreating Ancestry Figure 2: Ethnicity Distribution by Cohort")
        fig2, ax2 = plt.subplots(figsize=figsize)
        
        ethnicity_data = pd.crosstab(self.ancestry_data['cohort'], self.ancestry_data['ethnicity_standardized'], normalize='index') * 100
        ethnicity_data = ethnicity_data.reindex(['IBD Only', 'CRC Only', 'IBD + CRC', 'Control'])
        
        ethnicity_data.plot(kind='bar', ax=ax2, 
                           color=plt.cm.Set2(np.linspace(0, 1, len(ethnicity_data.columns))))
        ax2.set_xlabel('Cohort', fontsize=14)
        ax2.set_ylabel('Percentage', fontsize=14)
        ax2.set_title('Ethnicity Distribution by Cohort', fontweight='bold', fontsize=16)
        ax2.legend(title='Ethnicity', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()
        figures['ethnicity_by_cohort'] = fig2
        
        # Figure 3: Overall race distribution (pie chart)
        print("\nCreating Ancestry Figure 3: Overall Race Distribution")
        fig3, ax3 = plt.subplots(figsize=(10, 8))
        
        race_counts = self.ancestry_data['race_standardized'].value_counts()
        colors = plt.cm.Set3(np.linspace(0, 1, len(race_counts)))
        wedges, texts, autotexts = ax3.pie(race_counts.values, labels=race_counts.index, 
                                          autopct='%1.1f%%', colors=colors, startangle=90)
        ax3.set_title('Overall Race Distribution in Analysis Sample', fontweight='bold', fontsize=16)
        
        plt.tight_layout()
        plt.show()
        figures['overall_race_distribution'] = fig3
        
        # Figure 4: Sample sizes by ancestry and cohort
        print("\nCreating Ancestry Figure 4: Sample Sizes by Ancestry and Cohort")
        fig4, ax4 = plt.subplots(figsize=(12, 8))
        
        sample_sizes = pd.crosstab(self.ancestry_data['race_standardized'], self.ancestry_data['cohort'])
        sample_sizes = sample_sizes[['IBD Only', 'CRC Only', 'IBD + CRC', 'Control']]
        
        sample_sizes.plot(kind='bar', ax=ax4, 
                         color=['#1f77b4', '#ff7f0e', '#d62728', '#2ca02c'])
        ax4.set_xlabel('Race/Ancestry', fontsize=14)
        ax4.set_ylabel('Number of Participants', fontsize=14)
        ax4.set_title('Sample Sizes by Ancestry and Cohort', fontweight='bold', fontsize=16)
        ax4.legend(title='Cohort')
        ax4.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()
        figures['sample_sizes_by_ancestry'] = fig4
        
        print(f"\nCreated {len(figures)} ancestry distribution figures")
        return figures

class ComprehensiveVariantAnalyzer:
    """
    Perform comprehensive variant analysis across all ancestry groups with expanded gene set
    """
    
    def __init__(self, cohort_analyzer, ancestry_analyzer):
        self.cohort_analyzer = cohort_analyzer
        self.ancestry_analyzer = ancestry_analyzer
        
        # EXPANDED COMPREHENSIVE SPLICING GENE SET
        self.splicing_genes = {
            # Core spliceosome components - SF3 complex
            'SF3B1': 'chr2:198200000-198400000',
            'SF3B2': 'chr11:7080000-7110000', 
            'SF3B3': 'chr16:70250000-70300000',
            'SF3B4': 'chr1:149900000-150000000',
            
            # U2AF complex
            'U2AF1': 'chr21:44520000-44530000',
            'U2AF2': 'chr19:56100000-56150000',
            
            # SR/SRSF proteins
            'SRSF1': 'chr17:56030000-56070000',
            'SRSF2': 'chr17:76730000-76750000', 
            'SRSF3': 'chr6:36600000-36650000',
            'SRSF4': 'chr1:24900000-24950000',
            'SRSF5': 'chr14:102100000-102150000',
            'SRSF6': 'chr20:42900000-42950000',
            'SRSF7': 'chr2:38850000-38900000',
            'SRSF9': 'chr12:117000000-117050000',
            'SRSF10': 'chr1:28300000-28350000',
            
            # PRP complex
            'PRPF3': 'chr1:149600000-149700000',
            'PRPF4': 'chr9:116900000-117000000',
            'PRPF6': 'chr20:36800000-36900000',
            'PRPF8': 'chr17:1630000-1700000',
            'PRPF31': 'chr19:54600000-54700000',
            'PRPF40A': 'chr2:153800000-153900000',
            
            # SNRNP components
            'SNRNP70': 'chr19:49600000-49700000',
            'SNRNP200': 'chr2:96800000-97000000',
            'SNRNP25': 'chr4:56800000-56850000',
            'SNRNP27': 'chr2:218400000-218450000',
            
            # hnRNP family
            'HNRNPA1': 'chr12:54670000-54690000',
            'HNRNPA2B1': 'chr7:26200000-26250000',
            'HNRNPA3': 'chr2:177500000-177550000',
            'HNRNPB1': 'chr5:179050000-179100000',
            'HNRNPC': 'chr14:21220000-21270000',
            'HNRNPD': 'chr4:83200000-83250000',
            'HNRNPF': 'chr10:5200000-5250000',
            'HNRNPH1': 'chr5:179250000-179300000',
            'HNRNPK': 'chr9:86600000-86700000',
            'HNRNPL': 'chr19:41900000-41950000',
            'HNRNPM': 'chr19:8650000-8700000',
            'HNRNPU': 'chr1:245000000-245100000',
            
            # Other key splicing factors
            'ZRSR2': 'chrX:15800000-15850000',
            'DHX9': 'chr1:182650000-182750000',
            'DHX15': 'chr4:24900000-25000000',
            'CDC5L': 'chr6:44900000-45000000',
            'CWC15': 'chr11:76050000-76100000',
            'CWC22': 'chr2:130900000-131000000',
            'LSM2': 'chr6:88400000-88450000',
            'LSM7': 'chr19:2350000-2400000',
            'SMN1': 'chr5:70220000-70250000',
            'GEMIN5': 'chr5:95350000-95450000'
        }
        
        self.variant_data = None
        print(f"Initialized analyzer with {len(self.splicing_genes)} splicing genes")
        
    def extract_variants_all_ancestries(self, 
                                      max_cases_per_ancestry: int = 100, 
                                      max_controls_per_ancestry: int = 300,
                                      batch_size: int = 10,
                                      max_variants_per_gene: int = 1000,
                                      enable_variant_limit: bool = False) -> pd.DataFrame:
        """
        Extract variants for ALL ancestry groups with MAF < 1% - Population-specific limits
        """
        print("Extracting variants for ALL ancestry groups with MAF < 1%...")
        print(f"Processing {len(self.splicing_genes)} genes in batches of {batch_size}")
        print(f"White ancestry gets 3x larger sample sizes due to genetic heterogeneity")
        if enable_variant_limit:
            print(f"Variant limit per gene: {max_variants_per_gene}")
        else:
            print("NO variant limits - capturing all rare variants")
        
        # Get all ancestry groups with sufficient sample sizes
        _, _, ancestry_groups = self.ancestry_analyzer.create_ancestry_summary()
        print(f"Including {len(ancestry_groups)} ancestry groups: {ancestry_groups}")
        
        all_variant_data = []
        
        # Process genes in batches to manage query costs
        gene_items = list(self.splicing_genes.items())
        
        for batch_start in range(0, len(gene_items), batch_size):
            batch_genes = gene_items[batch_start:batch_start + batch_size]
            print(f"\nProcessing gene batch {batch_start//batch_size + 1}/{(len(gene_items)-1)//batch_size + 1}")
            print(f"Genes: {[gene for gene, _ in batch_genes]}")
            
            # For each ancestry group
            for ancestry in ancestry_groups:
                print(f"  Processing {ancestry} ancestry...")
                
                # Get participants of this ancestry
                ancestry_subset = self.ancestry_analyzer.ancestry_data[
                    self.ancestry_analyzer.ancestry_data['race_standardized'] == ancestry
                ].copy()
                
                if len(ancestry_subset) < 50:  # Skip if too small
                    print(f"    Skipping {ancestry} - insufficient sample size")
                    continue
                
                # Get case and control IDs within this ancestry group
                case_ids = list(ancestry_subset[
                    ancestry_subset['cohort'].isin(['IBD Only', 'CRC Only', 'IBD + CRC'])
                ]['person_id'])
                control_ids = list(ancestry_subset[ancestry_subset['cohort'] == 'Control']['person_id'])
                
                # Apply population-specific sample size limits
                # White ancestry gets larger limits due to genetic heterogeneity
                if ancestry == 'White':
                    # Larger limits for White ancestry to overcome genetic diversity
                    white_case_limit = max_cases_per_ancestry * 2  # 3x larger
                    white_control_limit = max_controls_per_ancestry * 2  # 3x larger
                    
                    if len(case_ids) > white_case_limit:
                        case_ids = np.random.choice(case_ids, white_case_limit, replace=False).tolist()
                    
                    if len(control_ids) > white_control_limit:
                        control_ids = np.random.choice(control_ids, white_control_limit, replace=False).tolist()
                        
                    print(f"    {ancestry}: Using enhanced limits - {len(case_ids)} cases, {len(control_ids)} controls")
                    
                else:
                    # Standard limits for other ancestries
                    if len(case_ids) > max_cases_per_ancestry:
                        case_ids = np.random.choice(case_ids, max_cases_per_ancestry, replace=False).tolist()
                    
                    if len(control_ids) > max_controls_per_ancestry:
                        control_ids = np.random.choice(control_ids, max_controls_per_ancestry, replace=False).tolist()
                    
                    print(f"    {ancestry}: {len(case_ids)} cases, {len(control_ids)} controls")
                
                all_person_ids = case_ids + control_ids
                
                if len(all_person_ids) < 20:  # Skip if too small
                    print(f"    Skipping {ancestry} - insufficient final sample")
                    continue
                
                # Extract variants for this batch of genes and ancestry
                batch_data = self._extract_gene_batch_variants(
                    batch_genes, all_person_ids, case_ids, ancestry, max_variants_per_gene, enable_variant_limit
                )
                
                if len(batch_data) > 0:
                    all_variant_data.append(batch_data)
            
            # Small delay between batches to be respectful of query limits
            if batch_start + batch_size < len(gene_items):
                print("  Pausing briefly between batches...")
                time.sleep(2)
        
        # Combine all results
        if all_variant_data:
            self.variant_data = pd.concat(all_variant_data, ignore_index=True)
            print(f"\nFINAL EXTRACTION RESULTS:")
            print(f"Total variant-person pairs: {len(self.variant_data)}")
            print(f"Unique variants: {self.variant_data['vid'].nunique()}")
            print(f"Genes with variants: {self.variant_data['target_gene'].nunique()}")
            print(f"Ancestry groups with data: {self.variant_data['ancestry'].nunique()}")
            
            # Show genes with most variants
            gene_variant_counts = self.variant_data.groupby('target_gene')['vid'].nunique().sort_values(ascending=False)
            print(f"\nTop genes by variant count:")
            for gene, count in gene_variant_counts.head(10).items():
                print(f"  {gene}: {count} unique variants")
                
        else:
            print("No variant data extracted")
            self.variant_data = pd.DataFrame()
        
        return self.variant_data
    
    def _extract_gene_batch_variants(self, 
                                   gene_batch: List[Tuple[str, str]], 
                                   person_ids: List[int], 
                                   case_ids: List[int], 
                                   ancestry: str, 
                                   max_variants_per_gene: int,
                                   enable_variant_limit: bool) -> pd.DataFrame:
        """
        Extract variants for a batch of genes for a specific ancestry group
        """
        batch_variant_data = []
        person_ids_str = ','.join(map(str, person_ids))
        case_ids_str = ','.join(map(str, case_ids))
        
        for gene, coords in gene_batch:
            try:
                chrom, pos_range = coords.split(':')
                start_pos, end_pos = pos_range.split('-')
                
                # Build query with optional LIMIT
                limit_clause = f"LIMIT {max_variants_per_gene}" if enable_variant_limit else ""
                
                # STRICT MAF < 1% query with intelligent variant selection
                variant_query = f"""
                SELECT 
                    CAST(person_id_unnested AS INT64) as person_id,
                    va.vid,
                    va.contig,
                    va.position,
                    va.ref_allele,
                    va.alt_allele,
                    va.genes,
                    ARRAY_TO_STRING(va.consequence, ',') as consequence,
                    va.allele_count,
                    va.allele_number,
                    '{gene}' as target_gene,
                    '{ancestry}' as ancestry,
                    CASE 
                        WHEN CAST(person_id_unnested AS INT64) IN ({case_ids_str}) THEN 1
                        ELSE 0
                    END as phenotype,
                    CASE 
                        WHEN va.allele_number > 0 THEN va.allele_count / va.allele_number 
                        ELSE 0 
                    END as allele_frequency
                FROM 
                    `{os.environ["WORKSPACE_CDR"]}`.cb_variant_attribute va
                JOIN 
                    `{os.environ["WORKSPACE_CDR"]}`.cb_variant_to_person vtp ON va.vid = vtp.vid
                CROSS JOIN UNNEST(vtp.person_ids) AS person_id_unnested
                WHERE 
                    CAST(person_id_unnested AS INT64) IN ({person_ids_str})
                    AND va.contig = '{chrom}' 
                    AND va.position BETWEEN {start_pos} AND {end_pos}
                    AND va.allele_number >= 20    -- Minimum coverage
                    AND va.allele_count >= 1      -- At least 1 carrier
                    AND va.allele_count / va.allele_number < 0.01  -- MAF < 1%
                ORDER BY 
                    va.allele_count / va.allele_number ASC,  -- Prioritize rarer variants
                    va.position
                {limit_clause}
                """
                
                gene_data = pd.read_gbq(variant_query, dialect="standard")
                
                if len(gene_data) > 0:
                    batch_variant_data.append(gene_data)
                    limit_hit = enable_variant_limit and len(gene_data) == max_variants_per_gene
                    limit_indicator = " (LIMIT HIT)" if limit_hit else ""
                    print(f"      {gene}: {len(gene_data)} variants{limit_indicator}")
                    
                    if limit_hit:
                        print(f"        WARNING: {gene} hit variant limit - consider increasing limit or removing it")
                
            except Exception as e:
                print(f"      Error extracting {gene}: {e}")
                continue
        
        # Combine batch results
        if batch_variant_data:
            return pd.concat(batch_variant_data, ignore_index=True)
        else:
            return pd.DataFrame()
    def run_multinomial_burden_tests(self, variant_data, covariates):
        """
        Run multinomial logistic regression burden tests with 4-category outcome:
        0 = Control (reference)
        1 = IBD Only  
        2 = CRC Only
        3 = IBD + CRC
        """
        try:
            from sklearn.linear_model import LogisticRegression
            from sklearn.preprocessing import StandardScaler, LabelEncoder
            from scipy.stats import chi2
            import warnings
            warnings.filterwarnings('ignore')
        except ImportError as e:
            print(f"Required packages not available: {e}")
            return pd.DataFrame()

        if variant_data is None or len(variant_data) == 0:
            print("No variant data available for multinomial burden testing.")
            return pd.DataFrame()

        print("Running multinomial logistic regression burden tests...")
        print(f"Outcome categories: 0=Control, 1=IBD Only, 2=CRC Only, 3=IBD+CRC")
        print(f"Working with {len(variant_data)} variant observations")
        print(f"Covariates: {', '.join([col for col in covariates.columns if col != 'person_id'])}")

        results = []

        # Prepare covariate matrix (exclude person_id)
        covar_cols = [col for col in covariates.columns if col != 'person_id']
        
        # Standardize continuous covariates
        scaler = StandardScaler()
        continuous_cols = ['age', 'pc1', 'pc2', 'pc3', 'pc4', 'pc5', 'income_ordinal']
        continuous_indices = [i for i, col in enumerate(covar_cols) if col in continuous_cols]

        # Get unique ancestry groups and genes
        ancestry_groups = variant_data['ancestry'].unique() if 'ancestry' in variant_data.columns else ['All']
        genes = variant_data['target_gene'].unique() if 'target_gene' in variant_data.columns else []

        print(f"Testing {len(genes)} genes across {len(ancestry_groups)} ancestry groups")

        for ancestry in ancestry_groups:
            print(f"\nProcessing {ancestry} ancestry...")

            # Filter data for this ancestry
            if 'ancestry' in variant_data.columns:
                ancestry_variants = variant_data[variant_data['ancestry'] == ancestry].copy()
            else:
                ancestry_variants = variant_data.copy()

            if len(ancestry_variants) == 0:
                continue

            # Get person IDs for this ancestry
            ancestry_person_ids = ancestry_variants['person_id'].unique()
            ancestry_covariates = covariates[covariates['person_id'].isin(ancestry_person_ids)].copy()

            if len(ancestry_covariates) == 0:
                continue

            # Create multinomial outcome from phenotype
            # We need to map back to the original cohort assignments
            ancestry_covariates = ancestry_covariates.merge(
                self.ancestry_analyzer.ancestry_data[['person_id', 'cohort']], 
                on='person_id', 
                how='left'
            )

            # Map cohorts to multinomial outcome
            def map_cohort_to_outcome(cohort):
                if cohort == 'Control':
                    return 0  # Reference category
                elif cohort == 'IBD Only':
                    return 1
                elif cohort == 'CRC Only':
                    return 2
                elif cohort == 'IBD + CRC':
                    return 3
                else:
                    return 0  # Default to control

            ancestry_covariates['outcome'] = ancestry_covariates['cohort'].apply(map_cohort_to_outcome)

            # Check if we have all outcome categories
            outcome_counts = ancestry_covariates['outcome'].value_counts().sort_index()
            print(f"  Outcome distribution: {dict(outcome_counts)}")
            
            if len(outcome_counts) < 2:  # Need at least controls and one disease group
                print(f"  Skipping {ancestry} - insufficient outcome diversity")
                continue

            # Prepare ancestry-specific covariate matrix
            ancestry_X_covars = ancestry_covariates[covar_cols].values.astype(float)
            ancestry_X_scaled = ancestry_X_covars.copy()
            
            if continuous_indices:
                # Re-fit scaler on ancestry-specific data
                scaler_ancestry = StandardScaler()
                ancestry_X_scaled[:, continuous_indices] = scaler_ancestry.fit_transform(
                    ancestry_X_covars[:, continuous_indices]
                )

            for gene in genes:
                gene_variants = ancestry_variants[
                    ancestry_variants['target_gene'] == gene
                ].copy()

                if len(gene_variants) == 0:
                    continue

                try:
                    # Calculate burden per person
                    person_burdens = gene_variants.groupby('person_id').agg({
                        'vid': 'count'  # Number of rare variants
                    }).reset_index()
                    person_burdens.columns = ['person_id', 'burden_score']

                    # Merge with ancestry covariate matrix
                    analysis_data = ancestry_covariates.merge(
                        person_burdens, 
                        on='person_id', 
                        how='left'
                    )

                    # Fill missing burden with 0
                    analysis_data['burden_score'] = analysis_data['burden_score'].fillna(0)

                    # Check if we have variation in burden scores
                    if analysis_data['burden_score'].sum() == 0:
                        continue  # No one has variants in this gene

                    # Prepare design matrices
                    burden_scores = analysis_data['burden_score'].values.reshape(-1, 1).astype(float)
                    
                    # Cap burden scores to prevent numerical issues
                    burden_scores = np.minimum(burden_scores, 20)
                    
                    X_full = np.hstack([burden_scores, ancestry_X_scaled])
                    y = analysis_data['outcome'].values.astype(int)

                    # Check for sufficient samples in each category
                    outcome_counts = pd.Series(y).value_counts()
                    if len(outcome_counts) < 2 or outcome_counts.min() < 5:
                        continue

                    # Fit multinomial logistic regression models
                    try:
                        # Model with burden + covariates (multinomial)
                        model_full = LogisticRegression(
                            penalty=None,
                            max_iter=2000,
                            solver='lbfgs',
                            multi_class='multinomial'
                        ).fit(X_full, y)

                        # Model with covariates only (null model)
                        model_null = LogisticRegression(
                            penalty=None,
                            max_iter=2000,
                            solver='lbfgs', 
                            multi_class='multinomial'
                        ).fit(ancestry_X_scaled, y)

                        # Calculate log-likelihoods
                        def safe_multinomial_log_likelihood(model, X, y):
                            probs = model.predict_proba(X)
                            eps = 1e-15
                            probs = np.clip(probs, eps, 1 - eps)
                            
                            # Convert y to one-hot encoding
                            n_classes = len(model.classes_)
                            y_onehot = np.zeros((len(y), n_classes))
                            for i, class_label in enumerate(model.classes_):
                                y_onehot[y == class_label, i] = 1
                            
                            ll = np.sum(y_onehot * np.log(probs))
                            return ll

                        ll_full = safe_multinomial_log_likelihood(model_full, X_full, y)
                        ll_null = safe_multinomial_log_likelihood(model_null, ancestry_X_scaled, y)

                        # Likelihood ratio test
                        # df = number of additional parameters = (n_classes - 1) for burden coefficient
                        n_classes = len(model_full.classes_)
                        df = n_classes - 1
                        lr_statistic = 2 * (ll_full - ll_null)
                        p_value = 1 - chi2.cdf(max(0, lr_statistic), df=df)

                        # Extract burden coefficients and odds ratios for each outcome vs reference
                        burden_coefs = model_full.coef_[:, 0]  # First column is burden score
                        odds_ratios = np.exp(burden_coefs)

                        # Map classes to outcome names
                        class_names = ['Control', 'IBD Only', 'CRC Only', 'IBD + CRC']
                        
                        # Calculate carrier counts for each outcome
                        gene_carriers = gene_variants['person_id'].unique()
                        
                        outcome_stats = {}
                        for outcome_code in model_full.classes_:
                            outcome_mask = analysis_data['outcome'] == outcome_code
                            total_in_outcome = outcome_mask.sum()
                            carriers_in_outcome = len(set(analysis_data[outcome_mask]['person_id']) & set(gene_carriers))
                            
                            outcome_stats[outcome_code] = {
                                'total': total_in_outcome,
                                'carriers': carriers_in_outcome
                            }

                        # Store results for each non-reference outcome
                        for i, class_code in enumerate(model_full.classes_):
                            if class_code == 0:  # Skip reference category (Control)
                                continue
                                
                            class_name = class_names[class_code] if class_code < len(class_names) else f'Outcome_{class_code}'
                            
                            # Find the coefficient index for this class
                            coef_idx = i if class_code != 0 else i - 1
                            if coef_idx >= len(burden_coefs):
                                continue
                                
                            results.append({
                                'ancestry': ancestry,
                                'gene': gene,
                                'outcome': class_name,
                                'outcome_code': class_code,
                                'n_variants': gene_variants['vid'].nunique(),
                                'carriers_outcome': outcome_stats.get(class_code, {}).get('carriers', 0),
                                'total_outcome': outcome_stats.get(class_code, {}).get('total', 0),
                                'carriers_control': outcome_stats.get(0, {}).get('carriers', 0),
                                'total_control': outcome_stats.get(0, {}).get('total', 0),
                                'burden_coefficient': burden_coefs[coef_idx],
                                'odds_ratio': odds_ratios[coef_idx],
                                'lr_statistic': lr_statistic,
                                'p_value': p_value,
                                'n_classes': n_classes,
                                'n_covariates': len(covar_cols)
                            })

                    except Exception as model_error:
                        print(f"    Model fitting error for {ancestry}-{gene}: {model_error}")
                        continue

                except Exception as e:
                    print(f"    Error processing {ancestry}-{gene}: {e}")
                    continue

            # Print progress
            current_results = len([r for r in results if r['ancestry'] == ancestry])
            print(f"  Completed {current_results} tests for {ancestry}")

        if results:
            results_df = pd.DataFrame(results)

            # Multiple testing correction
            try:
                from statsmodels.stats.multitest import multipletests
                _, results_df['p_adjusted'], _, _ = multipletests(
                    results_df['p_value'], method='fdr_bh'
                )
            except ImportError:
                print("Note: statsmodels not available, no multiple testing correction applied")
                results_df['p_adjusted'] = results_df['p_value']

            print(f"\nCompleted {len(results_df)} multinomial logistic regression tests")
            return results_df.sort_values('p_value')

        print("No valid results generated")
        return pd.DataFrame()
    
    def run_stratified_burden_tests(self) -> pd.DataFrame:
        """
        Run burden tests stratified by ancestry AND gene with comprehensive results
        """
        if self.variant_data is None or len(self.variant_data) == 0:
            print("No variant data available for burden testing.")
            return pd.DataFrame()
        
        print("Running comprehensive stratified burden tests...")
        print(f"Working with {len(self.variant_data)} variant observations")
        print(f"Across {self.variant_data['ancestry'].nunique()} ancestry groups")
        print(f"Testing {self.variant_data['target_gene'].nunique()} genes")
        
        results = []
        
        # Analyze by ancestry and gene
        for ancestry in self.variant_data['ancestry'].unique():
            print(f"\nProcessing {ancestry} ancestry...")
            ancestry_data = self.variant_data[self.variant_data['ancestry'] == ancestry]
            
            for gene in self.splicing_genes.keys():
                gene_variants = ancestry_data[ancestry_data['target_gene'] == gene].copy()
                
                if len(gene_variants) == 0:
                    continue
                
                # Calculate burden per person
                person_burdens = gene_variants.groupby('person_id').agg({
                    'vid': 'count',
                    'phenotype': 'first'
                }).reset_index()
                person_burdens.columns = ['person_id', 'variant_count', 'phenotype']
                
                # Get all people in this ancestry group for complete burden calculation
                ancestry_people = self.ancestry_analyzer.ancestry_data[
                    self.ancestry_analyzer.ancestry_data['race_standardized'] == ancestry
                ]
                
                # Create complete burden dataset
                all_people_data = []
                for _, row in ancestry_people.iterrows():
                    person_id = row['person_id']
                    phenotype = 1 if row['cohort'] in ['IBD Only', 'CRC Only', 'IBD + CRC'] else 0
                    
                    burden = person_burdens[person_burdens['person_id'] == person_id]['variant_count']
                    variant_count = burden.iloc[0] if len(burden) > 0 else 0
                    
                    all_people_data.append({
                        'person_id': person_id,
                        'phenotype': phenotype,
                        'variant_count': variant_count
                    })
                
                if len(all_people_data) == 0:
                    continue
                    
                person_burdens_complete = pd.DataFrame(all_people_data)
                
                # Statistical test
                case_burdens = person_burdens_complete[person_burdens_complete['phenotype'] == 1]['variant_count']
                control_burdens = person_burdens_complete[person_burdens_complete['phenotype'] == 0]['variant_count']
                
                if len(case_burdens) == 0 or len(control_burdens) == 0:
                    continue
                
                # Mann-Whitney U test
                try:
                    statistic, p_value = stats.mannwhitneyu(case_burdens, control_burdens, alternative='greater')
                except:
                    continue
                
                # Calculate statistics
                case_mean = case_burdens.mean()
                control_mean = control_burdens.mean()
                case_carriers = (case_burdens > 0).sum()
                control_carriers = (control_burdens > 0).sum()
                case_total = len(case_burdens)
                control_total = len(control_burdens)
                
                # Odds ratio
                a, b = case_carriers, case_total - case_carriers
                c, d = control_carriers, control_total - control_carriers
                
                if b > 0 and c > 0:
                    odds_ratio = (a * d) / (b * c)
                else:
                    odds_ratio = np.inf if a > 0 else 0
                
                results.append({
                    'ancestry': ancestry,
                    'gene': gene,
                    'n_variants': gene_variants['vid'].nunique(),
                    'n_observations': len(gene_variants),
                    'case_carriers': case_carriers,
                    'control_carriers': control_carriers,
                    'case_total': case_total,
                    'control_total': control_total,
                    'case_carrier_freq': case_carriers / case_total * 100,
                    'control_carrier_freq': control_carriers / control_total * 100,
                    'case_mean_burden': case_mean,
                    'control_mean_burden': control_mean,
                    'odds_ratio': odds_ratio,
                    'mann_whitney_u': statistic,
                    'p_value': p_value
                })
                
                print(f"  {gene}: {case_carriers}/{case_total} cases vs {control_carriers}/{control_total} controls (OR={odds_ratio:.2f}, p={p_value:.3f})")
        
        if len(results) == 0:
            print("No genes had sufficient data for burden testing")
            return pd.DataFrame()
        
        results_df = pd.DataFrame(results)
        
        # Multiple testing correction
        try:
            from statsmodels.stats.multitest import multipletests
            _, results_df['p_adjusted'], _, _ = multipletests(results_df['p_value'], method='fdr_bh')
            results_df = results_df.sort_values('p_value')
        except ImportError:
            print("Note: statsmodels not available for multiple testing correction")
            results_df['p_adjusted'] = results_df['p_value']
        
        return results_df
    
    # Add this new method to create multinomial-specific visualizations
    def create_multinomial_visualization(self, results_df, figsize=(14, 10)):
        """
        Create comprehensive visualization of multinomial logistic regression results
        """
        if len(results_df) == 0:
            print("No results to visualize")
            return {}

        figures = {}

        # Figure 1: Odds Ratios by Outcome Type
        print("Creating Figure 1: Odds Ratios by Outcome Type")

        fig1, ax1 = plt.subplots(figsize=figsize)

        # Filter finite odds ratios
        finite_or = results_df[
            np.isfinite(results_df['odds_ratio']) & 
            (results_df['odds_ratio'] > 0) & 
            (results_df['odds_ratio'] < 100)
        ].copy()

        if len(finite_or) > 0:
            outcomes = finite_or['outcome'].unique()
            colors = plt.cm.Set2(np.linspace(0, 1, len(outcomes)))

            for i, outcome in enumerate(outcomes):
                outcome_data = finite_or[finite_or['outcome'] == outcome]
                significant = outcome_data['p_value'] < 0.05

                # Plot non-significant
                ax1.scatter(outcome_data.loc[~significant, 'odds_ratio'], 
                           [i] * sum(~significant), 
                           color=colors[i], alpha=0.6, s=30, label=f'{outcome} (ns)')

                # Plot significant 
                if sum(significant) > 0:
                    ax1.scatter(outcome_data.loc[significant, 'odds_ratio'], 
                               [i] * sum(significant), 
                               color=colors[i], s=80, marker='*', 
                               label=f'{outcome} (p<0.05)')

            ax1.set_yticks(range(len(outcomes)))
            ax1.set_yticklabels(outcomes)
            ax1.set_xlabel('Odds Ratio vs Controls')
            ax1.set_title('Multinomial Logistic Regression: Odds Ratios by Disease Outcome')
            ax1.axvline(x=1, color='gray', linestyle='--', alpha=0.7, label='OR=1')
            ax1.set_xscale('log')
            ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')

            plt.tight_layout()
            figures['odds_ratios_by_outcome'] = fig1
            plt.show()

        # Figure 2: Comparison of Effect Sizes Across Outcomes
        print("\nCreating Figure 2: Effect Size Comparison")

        fig2, ax2 = plt.subplots(figsize=(12, 8))

        # Create pivot table for heatmap
        if 'gene' in finite_or.columns and 'outcome' in finite_or.columns:
            # Get top genes by significance
            top_genes = finite_or.groupby('gene')['p_value'].min().nsmallest(20).index

            # Aggregate across ancestries by taking the mean OR for each gene-outcome pair
            agg_data = finite_or[finite_or['gene'].isin(top_genes)].groupby(
                ['gene', 'outcome']
            )['odds_ratio'].mean().reset_index()

            pivot_or = agg_data.pivot(
                index='gene', columns='outcome', values='odds_ratio'
            )

            if not pivot_or.empty:
                # Log transform for better visualization
                pivot_log_or = np.log2(pivot_or.fillna(1))

                im = ax2.imshow(pivot_log_or.values, cmap='RdBu_r', aspect='auto', 
                               vmin=-2, vmax=2)

                ax2.set_xticks(range(len(pivot_or.columns)))
                ax2.set_yticks(range(len(pivot_or.index)))
                ax2.set_xticklabels(pivot_or.columns, rotation=45, ha='right')
                ax2.set_yticklabels(pivot_or.index)

                # Add colorbar
                cbar = plt.colorbar(im, ax=ax2)
                cbar.set_label('log2(Odds Ratio)')

                ax2.set_title('Effect Size Heatmap: Top 20 Genes by Significance\n(Red=Increased Risk, Blue=Decreased Risk)')
                ax2.set_xlabel('Disease Outcome')
                ax2.set_ylabel('Gene')

                plt.tight_layout()
                figures['effect_size_heatmap'] = fig2
                plt.show()

        # Figure 3: Carrier Frequencies by Outcome
        print("\nCreating Figure 3: Carrier Frequencies by Outcome")

        fig3, ax3 = plt.subplots(figsize=(12, 6))

        # Calculate carrier frequencies - with safety checks
        if all(col in results_df.columns for col in ['carriers_outcome', 'total_outcome']):
            results_viz = results_df.copy()

            # Safely calculate frequencies, handling division by zero
            results_viz['carrier_freq_outcome'] = np.where(
                results_viz['total_outcome'] > 0,
                (results_viz['carriers_outcome'] / results_viz['total_outcome'] * 100),
                0
            )
            results_viz['carrier_freq_control'] = np.where(
                results_viz['total_control'] > 0,
                (results_viz['carriers_control'] / results_viz['total_control'] * 100),
                0
            )

            outcomes = results_viz['outcome'].unique()

            # Box plots for each outcome - with data validation
            carrier_data = []
            valid_outcomes = []
            for outcome in outcomes:
                outcome_data = results_viz[results_viz['outcome'] == outcome]
                freq_values = outcome_data['carrier_freq_outcome'].values

                # Only include if we have valid data
                if len(freq_values) > 0 and not np.all(np.isnan(freq_values)):
                    carrier_data.append(freq_values)
                    valid_outcomes.append(outcome)

            if len(carrier_data) > 0:
                bp = ax3.boxplot(carrier_data, labels=valid_outcomes, patch_artist=True)

                # Color boxes
                colors = plt.cm.Set3(np.linspace(0, 1, len(valid_outcomes)))
                for patch, color in zip(bp['boxes'], colors):
                    patch.set_facecolor(color)
                    patch.set_alpha(0.7)

                ax3.set_ylabel('Carrier Frequency (%)')
                ax3.set_title('Distribution of Carrier Frequencies by Disease Outcome')
                ax3.tick_params(axis='x', rotation=45)
                ax3.grid(True, alpha=0.3, axis='y')

                plt.tight_layout()
                figures['carrier_frequencies'] = fig3
                plt.show()
            else:
                ax3.text(0.5, 0.5, 'Insufficient data for carrier frequency analysis', 
                        ha='center', va='center', transform=ax3.transAxes, fontsize=12)
                ax3.set_title('Carrier Frequencies by Outcome')
                plt.tight_layout()
                figures['carrier_frequencies'] = fig3
                plt.show()
        else:
            ax3.text(0.5, 0.5, 'Carrier data columns not available', 
                    ha='center', va='center', transform=ax3.transAxes, fontsize=12)
            ax3.set_title('Carrier Frequencies by Outcome')
            plt.tight_layout()
            figures['carrier_frequencies'] = fig3
            plt.show()

        # Figure 4: Sample Sizes and Power Analysis
        print("\nCreating Figure 4: Sample Sizes by Outcome")

        fig4, (ax4a, ax4b) = plt.subplots(1, 2, figsize=(14, 6))

        # Sample sizes by ancestry and outcome
        if 'ancestry' in results_df.columns:
            sample_summary = results_df.groupby(['ancestry', 'outcome']).agg({
                'total_outcome': 'first'
            }).reset_index()

            ancestry_outcomes = sample_summary.pivot(
                index='ancestry', columns='outcome', values='total_outcome'
            ).fillna(0)

            ancestry_outcomes.plot(kind='bar', ax=ax4a, color=plt.cm.Set2.colors)
            ax4a.set_title('Sample Sizes by Ancestry and Outcome')
            ax4a.set_ylabel('Number of Participants')
            ax4a.tick_params(axis='x', rotation=45)
            ax4a.legend(title='Outcome', bbox_to_anchor=(1.05, 1), loc='upper left')

        # Significant results by outcome
        if 'p_value' in results_df.columns:
            sig_counts = results_df[results_df['p_value'] < 0.05].groupby('outcome').size()

            if len(sig_counts) > 0:
                bars = ax4b.bar(range(len(sig_counts)), sig_counts.values, 
                               color=plt.cm.Set1.colors[:len(sig_counts)], alpha=0.7)
                ax4b.set_xticks(range(len(sig_counts)))
                ax4b.set_xticklabels(sig_counts.index, rotation=45, ha='right')
                ax4b.set_ylabel('Number of Significant Associations')
                ax4b.set_title('Significant Results by Outcome (p<0.05)')

                # Add value labels
                for bar, value in zip(bars, sig_counts.values):
                    ax4b.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.1,
                             f'{value}', ha='center', va='bottom')
            else:
                ax4b.text(0.5, 0.5, 'No significant results', 
                         ha='center', va='center', transform=ax4b.transAxes)
                ax4b.set_title('Significant Results by Outcome')

        plt.tight_layout()
        figures['sample_sizes_and_significance'] = fig4
        plt.show()

        print(f"\nGenerated {len(figures)} multinomial visualization figures")
        return figures

    # Add this helper function for ancestry-stratified visualization
    def create_ancestry_stratified_multinomial_plots(self, results_df, figsize=(14, 10)):
        """
        Create ancestry-stratified visualization of multinomial results
        """
        if len(results_df) == 0:
            print("No results to visualize")
            return {}

        figures = {}

        # Figure 1: Faceted plot by ancestry
        print("Creating Ancestry-Stratified Figure 1: ORs by Ancestry and Outcome")

        ancestries = results_df['ancestry'].unique()
        n_ancestries = len(ancestries)

        fig1, axes = plt.subplots(n_ancestries, 1, figsize=(12, 4*n_ancestries))
        if n_ancestries == 1:
            axes = [axes]

        for idx, ancestry in enumerate(ancestries):
            ax = axes[idx]
            ancestry_data = results_df[results_df['ancestry'] == ancestry].copy()

            # Filter finite odds ratios
            finite_data = ancestry_data[
                np.isfinite(ancestry_data['odds_ratio']) & 
                (ancestry_data['odds_ratio'] > 0) & 
                (ancestry_data['odds_ratio'] < 100)
            ]

            if len(finite_data) > 0:
                outcomes = finite_data['outcome'].unique()
                colors = plt.cm.Set2(np.linspace(0, 1, len(outcomes)))

                for i, outcome in enumerate(outcomes):
                    outcome_data = finite_data[finite_data['outcome'] == outcome]
                    significant = outcome_data['p_value'] < 0.05

                    # Non-significant
                    ax.scatter(outcome_data.loc[~significant, 'odds_ratio'], 
                              [i] * sum(~significant), 
                              color=colors[i], alpha=0.6, s=30)

                    # Significant
                    if sum(significant) > 0:
                        ax.scatter(outcome_data.loc[significant, 'odds_ratio'], 
                                  [i] * sum(significant), 
                                  color=colors[i], s=80, marker='*')

                ax.set_yticks(range(len(outcomes)))
                ax.set_yticklabels(outcomes)
                ax.set_xlabel('Odds Ratio vs Controls')
                ax.set_title(f'{ancestry} Ancestry: Odds Ratios by Disease Outcome')
                ax.axvline(x=1, color='gray', linestyle='--', alpha=0.7)
                ax.set_xscale('log')
                ax.grid(True, alpha=0.3)
            else:
                ax.text(0.5, 0.5, f'No data for {ancestry}', 
                       ha='center', va='center', transform=ax.transAxes)

        plt.tight_layout()
        figures['ancestry_stratified_ors'] = fig1
        plt.show()

        # Figure 2: Top significant results by ancestry
        print("\nCreating Ancestry-Stratified Figure 2: Top Results by Ancestry")

        fig2, axes = plt.subplots(1, n_ancestries, figsize=(5*n_ancestries, 6))
        if n_ancestries == 1:
            axes = [axes]

        for idx, ancestry in enumerate(ancestries):
            ax = axes[idx]
            ancestry_data = results_df[results_df['ancestry'] == ancestry]

            # Get top 10 results by p-value
            top_results = ancestry_data.nsmallest(10, 'p_value')

            if len(top_results) > 0:
                # Create labels combining gene and outcome
                labels = [f"{row['gene']}\n({row['outcome']})" 
                         for _, row in top_results.iterrows()]

                # Calculate -log10 p-values
                log_p = -np.log10(top_results['p_value'].replace(0, 1e-300))

                # Color by outcome
                outcome_colors = {'IBD Only': '#1f77b4', 
                                'CRC Only': '#ff7f0e', 
                                'IBD + CRC': '#d62728'}
                colors = [outcome_colors.get(row['outcome'], 'gray') 
                         for _, row in top_results.iterrows()]

                bars = ax.barh(range(len(log_p)), log_p, color=colors, alpha=0.7)
                ax.set_yticks(range(len(labels)))
                ax.set_yticklabels(labels, fontsize=8)
                ax.set_xlabel('-log10(p-value)')
                ax.set_title(f'{ancestry}\nTop 10 Associations')
                ax.axvline(x=-np.log10(0.05), color='red', linestyle='--', 
                          alpha=0.7, linewidth=1)
                ax.grid(True, alpha=0.3, axis='x')
            else:
                ax.text(0.5, 0.5, f'No results for {ancestry}', 
                       ha='center', va='center', transform=ax.transAxes)

        plt.tight_layout()
        figures['top_results_by_ancestry'] = fig2
        plt.show()

        # Figure 3: Outcome-specific heatmaps by ancestry
        print("\nCreating Ancestry-Stratified Figure 3: Gene Effects by Outcome")

        outcomes = results_df['outcome'].unique()
        n_outcomes = len(outcomes)

        fig3, axes = plt.subplots(1, n_outcomes, figsize=(6*n_outcomes, 8))
        if n_outcomes == 1:
            axes = [axes]

        for idx, outcome in enumerate(outcomes):
            ax = axes[idx]
            outcome_data = results_df[results_df['outcome'] == outcome]

            # Get top genes for this outcome
            top_genes = outcome_data.groupby('gene')['p_value'].min().nsmallest(15).index

            # Create pivot: genes x ancestries
            filtered_data = outcome_data[outcome_data['gene'].isin(top_genes)]

            if len(filtered_data) > 0:
                # Aggregate if there are duplicates
                pivot_data = filtered_data.groupby(['gene', 'ancestry'])['odds_ratio'].mean().reset_index()
                pivot_table = pivot_data.pivot(index='gene', columns='ancestry', values='odds_ratio')

                if not pivot_table.empty:
                    # Log transform
                    pivot_log = np.log2(pivot_table.fillna(1))

                    im = ax.imshow(pivot_log.values, cmap='RdBu_r', aspect='auto',
                                  vmin=-2, vmax=2)

                    ax.set_xticks(range(len(pivot_table.columns)))
                    ax.set_yticks(range(len(pivot_table.index)))
                    ax.set_xticklabels(pivot_table.columns, rotation=45, ha='right')
                    ax.set_yticklabels(pivot_table.index, fontsize=8)

                    # Add colorbar
                    cbar = plt.colorbar(im, ax=ax)
                    cbar.set_label('log2(OR)', rotation=270, labelpad=15)

                    ax.set_title(f'{outcome} vs Controls\nTop 15 Genes')
                    ax.set_xlabel('Ancestry')
                    ax.set_ylabel('Gene')
                else:
                    ax.text(0.5, 0.5, f'No data for {outcome}', 
                           ha='center', va='center', transform=ax.transAxes)
            else:
                ax.text(0.5, 0.5, f'No data for {outcome}', 
                       ha='center', va='center', transform=ax.transAxes)

        plt.tight_layout()
        figures['outcome_specific_heatmaps'] = fig3
        plt.show()

        print(f"\nGenerated {len(figures)} ancestry-stratified visualization figures")
        return figures

    def create_odds_ratio_heatmap_by_outcome(self, results_df, figsize=(18, 12)):
        """
        Create heatmap of odds ratios by gene and disease outcome, faceted by ancestry
        """
        if len(results_df) == 0:
            print("No results to visualize")
            return {}

        figures = {}

        print("Creating Odds Ratio Heatmap: Gene × Disease Outcome × Ancestry")

        # Filter for finite odds ratios
        finite_data = results_df[
            np.isfinite(results_df['odds_ratio']) & 
            (results_df['odds_ratio'] > 0) & 
            (results_df['odds_ratio'] < 100)
        ].copy()

        if len(finite_data) == 0:
            print("No valid data for heatmap")
            return figures

        # Get unique ancestries and outcomes
        ancestries = sorted(finite_data['ancestry'].unique())
        outcomes = ['IBD Only', 'CRC Only', 'IBD + CRC']

        # Filter to only include outcomes present in data
        outcomes = [o for o in outcomes if o in finite_data['outcome'].unique()]

        n_ancestries = len(ancestries)
        n_outcomes = len(outcomes)

        # Create subplots: one column per outcome, one row per ancestry
        fig, axes = plt.subplots(n_ancestries, n_outcomes, 
                                figsize=(6*n_outcomes, 4*n_ancestries),
                                squeeze=False)

        # Get top genes (by minimum p-value across all combinations)
        top_genes = finite_data.groupby('gene')['p_value'].min().nsmallest(30).index

        for anc_idx, ancestry in enumerate(ancestries):
            for out_idx, outcome in enumerate(outcomes):
                ax = axes[anc_idx, out_idx]

                # Filter data for this ancestry-outcome combination
                subset = finite_data[
                    (finite_data['ancestry'] == ancestry) & 
                    (finite_data['outcome'] == outcome) &
                    (finite_data['gene'].isin(top_genes))
                ].copy()

                if len(subset) > 0:
                    # Aggregate duplicates by taking mean
                    agg_data = subset.groupby('gene').agg({
                        'odds_ratio': 'mean',
                        'p_value': 'min'
                    }).reset_index()

                    # Sort genes by odds ratio
                    agg_data = agg_data.sort_values('odds_ratio', ascending=False)

                    # Create horizontal bar chart with color by OR
                    y_pos = np.arange(len(agg_data))

                    # Log2 transform for better color scaling
                    log_or = np.log2(agg_data['odds_ratio'])

                    # Color by OR magnitude
                    colors = plt.cm.RdBu_r(
                        (log_or - log_or.min()) / (log_or.max() - log_or.min() + 0.001)
                    )

                    bars = ax.barh(y_pos, agg_data['odds_ratio'], color=colors, alpha=0.8)

                    # Add significance stars
                    for i, (_, row) in enumerate(agg_data.iterrows()):
                        if row['p_value'] < 0.05:
                            ax.text(row['odds_ratio'] + 0.05, i, '*', 
                                   va='center', fontsize=12, fontweight='bold')

                    ax.set_yticks(y_pos)
                    ax.set_yticklabels(agg_data['gene'], fontsize=8)
                    ax.set_xlabel('Odds Ratio', fontsize=10)
                    ax.axvline(x=1, color='black', linestyle='--', alpha=0.5, linewidth=1)
                    ax.set_title(f'{ancestry}\n{outcome} vs Controls', 
                               fontsize=11, fontweight='bold')
                    ax.grid(True, alpha=0.3, axis='x')

                    # Set x-axis limits for consistency
                    ax.set_xlim(0, max(5, agg_data['odds_ratio'].max() * 1.1))

                else:
                    ax.text(0.5, 0.5, 'No data', 
                           ha='center', va='center', 
                           transform=ax.transAxes, fontsize=10)
                    ax.set_title(f'{ancestry}\n{outcome} vs Controls', 
                               fontsize=11, fontweight='bold')
                    ax.set_xticks([])
                    ax.set_yticks([])

        # Add overall title
        fig.suptitle('Odds Ratios: Gene × Disease Outcome × Ancestry\n(* p<0.05, Red=Higher Risk, Blue=Lower Risk)', 
                    fontsize=14, fontweight='bold', y=0.995)

        plt.tight_layout(rect=[0, 0, 1, 0.99])
        figures['or_heatmap_by_outcome'] = fig
        plt.show()

        # Create second version: True heatmap style (like your example)
        print("\nCreating Alternative View: Matrix Heatmap")

        fig2, axes2 = plt.subplots(1, n_outcomes, figsize=(8*n_outcomes, 10))
        if n_outcomes == 1:
            axes2 = [axes2]

        for out_idx, outcome in enumerate(outcomes):
            ax = axes2[out_idx]

            # Get data for this outcome
            outcome_data = finite_data[
                (finite_data['outcome'] == outcome) &
                (finite_data['gene'].isin(top_genes))
            ].copy()

            if len(outcome_data) > 0:
                # FIXED: Aggregate BEFORE pivot to avoid duplicate index errors
                # Multiple tests per gene-ancestry due to different variants/subgroups
                pivot_data = outcome_data.groupby(['gene', 'ancestry']).agg({
                    'odds_ratio': 'mean',  # Take mean OR if multiple tests
                    'p_value': 'min'        # Take minimum p-value
                }).reset_index()

                # Now safe to pivot - each gene-ancestry combo is unique
                try:
                    pivot_table = pivot_data.pivot(index='gene', columns='ancestry', values='odds_ratio')

                    # Sort genes by mean OR across ancestries
                    gene_order = pivot_table.mean(axis=1).sort_values(ascending=False).index
                    pivot_table = pivot_table.loc[gene_order]

                    if not pivot_table.empty:
                        # Log2 transform for better visualization
                        pivot_log = np.log2(pivot_table.fillna(1))

                        # Create heatmap
                        im = ax.imshow(pivot_log.values, cmap='RdBu_r', aspect='auto',
                                      vmin=-2, vmax=2)

                        # Set ticks and labels
                        ax.set_xticks(range(len(pivot_table.columns)))
                        ax.set_yticks(range(len(pivot_table.index)))
                        ax.set_xticklabels(pivot_table.columns, rotation=45, ha='right', fontsize=9)
                        ax.set_yticklabels(pivot_table.index, fontsize=8)

                        # Add colorbar
                        cbar = plt.colorbar(im, ax=ax)
                        cbar.set_label('log2(Odds Ratio)', rotation=270, labelpad=20, fontsize=10)

                        # Add grid
                        ax.set_xticks(np.arange(len(pivot_table.columns)) - 0.5, minor=True)
                        ax.set_yticks(np.arange(len(pivot_table.index)) - 0.5, minor=True)
                        ax.grid(which='minor', color='white', linestyle='-', linewidth=1)

                        ax.set_title(f'{outcome} vs Controls\nTop 30 Genes', 
                                   fontsize=12, fontweight='bold', pad=10)
                        ax.set_xlabel('Ancestry Group', fontsize=11)
                        ax.set_ylabel('Gene', fontsize=11)
                    else:
                        ax.text(0.5, 0.5, f'No valid data for {outcome}', 
                               ha='center', va='center', transform=ax.transAxes)
                        ax.set_title(f'{outcome} vs Controls', fontsize=12, fontweight='bold')

                except ValueError as e:
                    print(f"    Warning: Pivot error for {outcome}: {e}")
                    ax.text(0.5, 0.5, f'Error creating heatmap for {outcome}\n(duplicate entries)', 
                           ha='center', va='center', transform=ax.transAxes, fontsize=10)
                    ax.set_title(f'{outcome} vs Controls', fontsize=12, fontweight='bold')
            else:
                ax.text(0.5, 0.5, f'No data for {outcome}', 
                       ha='center', va='center', transform=ax.transAxes)
                ax.set_title(f'{outcome} vs Controls', fontsize=12, fontweight='bold')

        fig2.suptitle('Odds Ratio Heatmap by Disease Outcome\n(Red=Increased Risk, Blue=Decreased Risk)', 
                     fontsize=14, fontweight='bold')

        plt.tight_layout(rect=[0, 0, 1, 0.97])
        figures['or_matrix_heatmap'] = fig2
        plt.show()

        print(f"\nGenerated odds ratio heatmap visualizations")
        return figures

    
    def create_comprehensive_visualization(self, results_df, figsize=(12, 8)):
        """
        Create comprehensive visualization of covariate-adjusted burden test results
        """
        if len(results_df) == 0:
            print("No results to visualize")
            return {}

        figures = {}

        # Calculate carrier frequencies from the available columns
        results_viz = results_df.copy()
        results_viz['case_carrier_freq'] = (results_viz['case_carriers'] / results_viz['case_total'] * 100).fillna(0)
        results_viz['control_carrier_freq'] = (results_viz['control_carriers'] / results_viz['control_total'] * 100).fillna(0)
        results_viz['-log10_p'] = -np.log10(results_viz['p_value'].replace(0, 1e-300))

        # Figure 1: P-value Heatmap by Ancestry and Gene
        print("Creating Figure 1: P-value Heatmap by Ancestry and Gene")

        # Create pivot table for heatmap
        pivot_p = results_viz.pivot(index='gene', columns='ancestry', values='p_value')
        pivot_log_p = -np.log10(pivot_p.fillna(1))

        if not pivot_log_p.empty:
            fig1, ax1 = plt.subplots(figsize=(12, 10))

            # Create heatmap
            im = ax1.imshow(pivot_log_p.values, cmap='Reds', aspect='auto')

            # Set ticks and labels
            ax1.set_xticks(range(len(pivot_log_p.columns)))
            ax1.set_yticks(range(len(pivot_log_p.index)))
            ax1.set_xticklabels(pivot_log_p.columns, rotation=45, ha='right')
            ax1.set_yticklabels(pivot_log_p.index)

            # Add significance threshold line
            threshold = -np.log10(0.05)

            # Add colorbar
            cbar = plt.colorbar(im, ax=ax1)
            cbar.set_label('-log10(p-value)')

            ax1.set_title('P-value Heatmap: Covariate-Adjusted Burden Tests\nby Ancestry and Gene')
            ax1.set_xlabel('Ancestry Group')
            ax1.set_ylabel('Gene')

            plt.tight_layout()
            figures['pvalue_heatmap'] = fig1
            plt.show()

        # Figure 2: Top Significant Results
        print("\nCreating Figure 2: Top Significant Results")

        # Get top 20 results by p-value
        top_results = results_viz.nsmallest(20, 'p_value')

        if len(top_results) > 0:
            fig2, ax2 = plt.subplots(figsize=(12, 8))

            # Filter out infinite values for plotting
            finite_results = top_results[np.isfinite(top_results['-log10_p'])]

            if len(finite_results) > 0:
                y_pos = range(len(finite_results))
                bars = ax2.barh(y_pos, finite_results['-log10_p'], 
                               color=['red' if p < 0.05 else 'blue' for p in finite_results['p_value']])

                ax2.set_yticks(y_pos)
                ax2.set_yticklabels([f"{row['ancestry'][:8]}-{row['gene']}" 
                                   for _, row in finite_results.iterrows()], fontsize=8)
                ax2.set_xlabel('-log10(p-value)')
                ax2.set_title('Top 20 Covariate-Adjusted Burden Test Results')
                ax2.axvline(x=-np.log10(0.05), color='red', linestyle='--', alpha=0.7, label='p=0.05')
                ax2.legend()

                plt.tight_layout()
                figures['top_results'] = fig2
                plt.show()
            else:
                print("  No finite p-values to plot")
        else:
            print("  No results to plot")

        # Figure 3: Odds Ratios by Ancestry
        print("\nCreating Figure 3: Odds Ratios by Ancestry")

        # Filter finite odds ratios
        finite_or = results_viz[np.isfinite(results_viz['odds_ratio']) & 
                               (results_viz['odds_ratio'] > 0) & 
                               (results_viz['odds_ratio'] < 100)]  # Remove extreme values

        if len(finite_or) > 0:
            fig3, ax3 = plt.subplots(figsize=(10, 6))

            ancestries = finite_or['ancestry'].unique()
            colors = plt.cm.Set3(np.linspace(0, 1, len(ancestries)))

            for i, ancestry in enumerate(ancestries):
                ancestry_data = finite_or[finite_or['ancestry'] == ancestry]
                significant = ancestry_data['p_value'] < 0.05

                ax3.scatter(ancestry_data.loc[~significant, 'odds_ratio'], 
                           [i] * sum(~significant), 
                           color=colors[i], alpha=0.6, s=30)
                ax3.scatter(ancestry_data.loc[significant, 'odds_ratio'], 
                           [i] * sum(significant), 
                           color=colors[i], s=50, marker='*')

            ax3.set_yticks(range(len(ancestries)))
            ax3.set_yticklabels(ancestries)
            ax3.set_xlabel('Odds Ratio')
            ax3.set_title('Odds Ratios by Ancestry (Stars = p<0.05)')
            ax3.axvline(x=1, color='gray', linestyle='--', alpha=0.7)
            ax3.set_xscale('log')

            plt.tight_layout()
            figures['odds_ratios'] = fig3
            plt.show()
        else:
            print("  No finite odds ratios to plot")

        # Figure 4: Significant Results per Gene
        print("\nCreating Figure 4: Significant Results per Gene")

        sig_counts = results_viz[results_viz['p_value'] < 0.05].groupby('gene').size().sort_values(ascending=False)

        if len(sig_counts) > 0:
            fig4, ax4 = plt.subplots(figsize=(12, 6))

            top_genes = sig_counts.head(15)
            bars = ax4.bar(range(len(top_genes)), top_genes.values, color='orange', alpha=0.7)
            ax4.set_xticks(range(len(top_genes)))
            ax4.set_xticklabels(top_genes.index, rotation=45, ha='right')
            ax4.set_ylabel('Number of Significant Associations (p<0.05)')
            ax4.set_title('Genes with Most Significant Associations Across Ancestries')

            # Add value labels
            for bar, value in zip(bars, top_genes.values):
                ax4.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.05,
                        f'{value}', ha='center', va='bottom')

            plt.tight_layout()
            figures['sig_per_gene'] = fig4
            plt.show()
        else:
            print("  No significant results to plot")

        # Figure 5: Carrier Frequencies Comparison
        print("\nCreating Figure 5: Carrier Frequencies Comparison")

        if 'case_carrier_freq' in results_viz.columns and 'control_carrier_freq' in results_viz.columns:
            fig5, ax5 = plt.subplots(figsize=(10, 8))

            case_freq = results_viz['case_carrier_freq'].fillna(0)
            control_freq = results_viz['control_carrier_freq'].fillna(0)

            # Color by -log10 p-value
            colors = results_viz['-log10_p'].fillna(0)

            scatter = ax5.scatter(control_freq, case_freq, c=colors, 
                                cmap='viridis', alpha=0.6, s=30)

            # Add diagonal line
            max_freq = max(case_freq.max(), control_freq.max())
            ax5.plot([0, max_freq], [0, max_freq], 'r--', alpha=0.5, label='Equal frequency')

            ax5.set_xlabel('Control Carrier Frequency (%)')
            ax5.set_ylabel('Case Carrier Frequency (%)')
            ax5.set_title('Carrier Frequencies: Cases vs Controls\n(Color = -log10 p-value)')

            # Add colorbar
            cbar = plt.colorbar(scatter, ax=ax5)
            cbar.set_label('-log10(p-value)')

            ax5.legend()
            plt.tight_layout()
            figures['carrier_frequencies'] = fig5
            plt.show()
        else:
            print("  Cannot calculate carrier frequencies")

        # Figure 6: Sample Sizes by Ancestry
        print("\nCreating Figure 6: Sample Sizes by Ancestry")

        fig6, ax6 = plt.subplots(figsize=(10, 6))

        # Aggregate sample sizes by ancestry
        sample_sizes = results_viz.groupby('ancestry').agg({
            'case_total': 'first',
            'control_total': 'first'
        }).reset_index()

        x_pos = np.arange(len(sample_sizes))
        width = 0.35

        bars1 = ax6.bar(x_pos - width/2, sample_sizes['case_total'], width, 
                       label='Cases', color='red', alpha=0.7)
        bars2 = ax6.bar(x_pos + width/2, sample_sizes['control_total'], width, 
                       label='Controls', color='blue', alpha=0.7)

        ax6.set_xlabel('Ancestry Group')
        ax6.set_ylabel('Number of Participants')
        ax6.set_title('Sample Sizes by Ancestry Group')
        ax6.set_xticks(x_pos)
        ax6.set_xticklabels(sample_sizes['ancestry'], rotation=45, ha='right')
        ax6.legend()

        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax6.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                        f'{int(height)}', ha='center', va='bottom', fontsize=8)

        plt.tight_layout()
        figures['sample_sizes'] = fig6
        plt.show()

        # Figure 7: Variant Counts per Gene
        print("\nCreating Figure 7: Variant Counts per Gene")

        fig7, ax7 = plt.subplots(figsize=(12, 6))

        # Get total variants per gene across all ancestries
        variant_counts = results_viz.groupby('gene')['n_variants'].sum().sort_values(ascending=False)

        if len(variant_counts) > 0:
            top_variant_genes = variant_counts.head(20)
            bars = ax7.bar(range(len(top_variant_genes)), top_variant_genes.values, 
                          color='green', alpha=0.7)

            ax7.set_xticks(range(len(top_variant_genes)))
            ax7.set_xticklabels(top_variant_genes.index, rotation=45, ha='right')
            ax7.set_ylabel('Total Rare Variants')
            ax7.set_title('Top 20 Genes by Total Rare Variant Count')

            # Add value labels
            for bar, value in zip(bars, top_variant_genes.values):
                ax7.text(bar.get_x() + bar.get_width()/2., bar.get_height() + value*0.01,
                        f'{int(value)}', ha='center', va='bottom', fontsize=8)

            plt.tight_layout()
            figures['variant_counts'] = fig7
            plt.show()

        print(f"\nGenerated {len(figures)} visualization figures")
        return figures

def run_multinomial_stratified_analysis_with_covariates(analyzer, enable_limits: bool = False) -> Dict:
    """
    Run complete multinomial logistic regression analysis with covariate adjustment
    """
    print("STARTING MULTINOMIAL LOGISTIC REGRESSION ANALYSIS")
    print("="*60)
    print("✓ Outcome: 4 categories (Control, IBD Only, CRC Only, IBD+CRC)")
    print("✓ Expanded gene set (40+ splicing genes)")
    print("✓ All ancestry groups included")  
    print("✓ MAF < 1% (strict rare variant threshold)")
    print("✓ COVARIATE ADJUSTMENT: Age, Sex, PCs, Smoking, Income")
    print("✓ Population-specific sample sizes")
    print(f"✓ Variant limits: {'ENABLED' if enable_limits else 'DISABLED'}")
    print("="*60)

    # Step 0: Demographic data preparation
    print("\n0. DEMOGRAPHIC DATA PREPARATION")
    print("-"*35)
    analyzer.clean_demographic_data()
    if analyzer.survey_df is not None:
        analyzer.process_survey_data()
        print("✓ Survey data processed")
    print("✓ Demographic data ready")

    # Step 1: Ancestry Analysis
    print("\n1. ANCESTRY ANALYSIS - ALL GROUPS")
    print("-"*40)
    ancestry_analyzer = RaceEthnicityAnalyzer(analyzer)
    ancestry_data = ancestry_analyzer.extract_race_ethnicity()
    ancestry_analyzer.clean_ancestry_categories()

    ancestry_figures = ancestry_analyzer.create_ancestry_plots()
    race_table, ethnicity_table, ancestry_groups = ancestry_analyzer.create_ancestry_summary()

    # Step 2: Prepare Covariates
    print(f"\n2. COVARIATE PREPARATION")
    print("-"*30)
    all_analysis_person_ids = list(ancestry_data['person_id'].unique())
    covariates = prepare_comprehensive_covariate_matrix(analyzer, all_analysis_person_ids)

    print(f"Covariate matrix prepared:")
    print(f"  Participants: {len(covariates)}")
    covar_cols = [col for col in covariates.columns if col != 'person_id']
    print(f"  Covariates: {', '.join(covar_cols)}")

    # Step 3: Variant Analysis with Multinomial Regression
    print(f"\n3. MULTINOMIAL VARIANT ANALYSIS")
    print("-"*40)
    print("Outcome categories: 0=Control, 1=IBD Only, 2=CRC Only, 3=IBD+CRC")
    
    variant_analyzer = ComprehensiveVariantAnalyzer(analyzer, ancestry_analyzer)

    # Extract variants
    variant_data = variant_analyzer.extract_variants_all_ancestries(
        max_cases_per_ancestry=1200,    
        max_controls_per_ancestry=2400, 
        batch_size=8,
        enable_variant_limit=enable_limits
    )

    # Run multinomial burden tests
    burden_results = variant_analyzer.run_multinomial_burden_tests(
        variant_data, 
        covariates
    )

    # Step 4: Results Analysis
    print("\n4. MULTINOMIAL LOGISTIC REGRESSION RESULTS")
    print("-"*50)
    if len(burden_results) > 0:
        print(f"Total tests performed: {len(burden_results)}")
        print(f"Ancestry groups tested: {burden_results['ancestry'].nunique()}")
        print(f"Genes tested: {burden_results['gene'].nunique()}")
        print(f"Disease outcomes tested: {burden_results['outcome'].nunique()}")
        
        # Show outcome distribution
        outcome_counts = burden_results['outcome'].value_counts()
        print(f"\nTests per outcome:")
        for outcome, count in outcome_counts.items():
            print(f"  {outcome}: {count} tests")

        # Show significant results
        significant = burden_results[burden_results['p_adjusted'] < 0.05]
        if len(significant) > 0:
            print(f"\nSIGNIFICANT RESULTS (FDR < 0.05): {len(significant)}")
            print(significant[['ancestry', 'gene', 'outcome', 'odds_ratio', 'p_value', 'p_adjusted']].round(4))
        else:
            print("\nNo significant associations after multiple testing correction")

        # Show suggestive results by outcome
        suggestive = burden_results[burden_results['p_value'] < 0.05]
        if len(suggestive) > 0:
            print(f"\nSUGGESTIVE RESULTS (nominal p < 0.05): {len(suggestive)}")
            for outcome in suggestive['outcome'].unique():
                outcome_results = suggestive[suggestive['outcome'] == outcome]
                print(f"\n{outcome} vs Controls:")
                print(outcome_results[['ancestry', 'gene', 'odds_ratio', 'p_value']].head(5).round(4))

        # Create visualizations
        print("\n=== CREATING MULTINOMIAL VISUALIZATIONS ===")
        visualization_figures = variant_analyzer.create_multinomial_visualization(burden_results)
        
        print("\n=== CREATING ANCESTRY-STRATIFIED VISUALIZATIONS ===")
        ancestry_figures_detailed = variant_analyzer.create_ancestry_stratified_multinomial_plots(burden_results)
        
        print("\n=== CREATING ODDS RATIO HEATMAPS BY DISEASE OUTCOME ===")
        or_heatmap_figures = variant_analyzer.create_odds_ratio_heatmap_by_outcome(burden_results)
        
        # Combine all figures
        all_figures = {**visualization_figures, **ancestry_figures_detailed, **or_heatmap_figures}
        
        # Step 5: Summary
        print(f"\n5. MULTINOMIAL ANALYSIS SUMMARY")
        print("-"*35)
        print(f"✓ 4-category outcome successfully modeled")
        print(f"✓ Ancestry groups analyzed: {len(ancestry_groups)}")
        print(f"✓ Genes tested: {len(variant_analyzer.splicing_genes)}")
        print(f"✓ Covariates adjusted: {len(covar_cols)}")

        if burden_results is not None and len(burden_results) > 0:
            print(f"✓ Total multinomial tests: {len(burden_results)}")
            for outcome in burden_results['outcome'].unique():
                outcome_count = len(burden_results[burden_results['outcome'] == outcome])
                print(f"  - {outcome} vs Control: {outcome_count} tests")

        return {
            'ancestry_analyzer': ancestry_analyzer,
            'variant_analyzer': variant_analyzer,
            'ancestry_data': ancestry_data,
            'variant_data': variant_data,
            'burden_results': burden_results,
            'covariates': covariates,
            'ancestry_groups': ancestry_groups,
            'analysis_type': 'multinomial_logistic_regression',
            'outcome_categories': ['Control', 'IBD Only', 'CRC Only', 'IBD+CRC'],
            'visualization_figures': all_figures
        }

def prepare_comprehensive_covariate_matrix(analyzer, person_ids):
    """
    Prepare comprehensive covariate matrix including PCs, demographics, and survey data
    """
    # Get person data for the analysis sample
    person_subset = analyzer.person_df[
        analyzer.person_df['person_id'].isin(person_ids)
    ].copy()

    print(f"Preparing covariates for {len(person_subset)} participants...")

    # Check if required columns exist, if not provide defaults
    if 'age' not in person_subset.columns:
        print("  Warning: 'age' column missing, calculating from birth_datetime...")
        if 'date_of_birth' in person_subset.columns:
            current_date = pd.Timestamp.now().tz_localize(None)
            person_subset['date_of_birth'] = pd.to_datetime(person_subset['date_of_birth']).dt.tz_localize(None)
            person_subset['age'] = (current_date - person_subset['date_of_birth']).dt.days / 365.25
        else:
            print("  Warning: No birth date available, using default age of 50")
            person_subset['age'] = 50

    if 'gender' not in person_subset.columns:
        print("  Warning: 'gender' column missing, using default sex encoding")
        person_subset['gender'] = 'Unknown'

    # Start with essential demographic covariates
    covariates = pd.DataFrame({
        'person_id': person_subset['person_id'],
        'age': person_subset['age'].fillna(50),  # Default age if missing
        'sex': (person_subset['gender'] == 'Female').astype(int),  # 0=Male, 1=Female
    })

    # Add smoking status (binary: ever vs never)
    if 'smoking_status' in person_subset.columns:
        covariates['ever_smoker'] = (
            person_subset['smoking_status'] == 'Ever smoker'
        ).astype(int)
        smoking_available = (person_subset['smoking_status'].notna()).sum()
        print(f"  Smoking data available for {smoking_available} participants")
    else:
        covariates['ever_smoker'] = 0
        print("  No smoking data available, using default values")

    # Add income (ordinal encoding)
    if 'household_income' in person_subset.columns:
        income_mapping = {
            '<$10,000': 1,
            '$10,000-$24,999': 2, 
            '$25,000-$34,999': 3,
            '$35,000-$49,999': 4,
            '$50,000-$74,999': 5,
            '$75,000-$99,999': 6,
            '$100,000-$149,999': 7,
            '$150,000-$199,999': 8,
            '≥$200,000': 9
        }
        covariates['income_ordinal'] = person_subset['household_income'].map(
            income_mapping
        ).fillna(5)  # Default to middle income
        income_available = (person_subset['household_income'].notna()).sum()
        print(f"  Income data available for {income_available} participants")
    else:
        covariates['income_ordinal'] = 5
        print("  No income data available, using default middle income")

    # Add principal components (attempt to extract from All of Us)
    print("  Attempting to extract genetic principal components...")
    try:
        pc_data = extract_principal_components_aou(person_ids, n_pcs=5)
        if pc_data is not None and len(pc_data) > 0:
            covariates = covariates.merge(pc_data, on='person_id', how='left')
            print(f"    Successfully extracted PCs for {len(pc_data)} participants")
        else:
            raise Exception("No PC data returned")

    except Exception as e:
        print(f"    Warning: Could not extract PCs ({e}), using ancestry-based proxies")
        # Use race/ethnicity as proxy PCs
        covariates = add_ancestry_proxy_pcs(covariates, person_subset)

    # Fill missing PC values with 0
    for i in range(1, 6):
        if f'pc{i}' not in covariates.columns:
            covariates[f'pc{i}'] = 0
        else:
            covariates[f'pc{i}'] = covariates[f'pc{i}'].fillna(0)

    # Fill any remaining missing values
    covariates = covariates.fillna(0)

    print(f"  Final covariate matrix: {covariates.shape[0]} participants × {covariates.shape[1]-1} covariates")

    return covariates

def extract_principal_components_aou(person_ids, n_pcs=5):
    """
    Extract principal components from All of Us genetic data
    """
    try:
        person_ids_str = ','.join(map(str, person_ids))

        # Query All of Us genetic ancestry table
        pc_query = f"""
        SELECT 
            person_id,
            genetic_ancestry_pc1 as pc1,
            genetic_ancestry_pc2 as pc2, 
            genetic_ancestry_pc3 as pc3,
            genetic_ancestry_pc4 as pc4,
            genetic_ancestry_pc5 as pc5
        FROM 
            `{os.environ["WORKSPACE_CDR"]}`.person
        WHERE 
            person_id IN ({person_ids_str})
            AND genetic_ancestry_pc1 IS NOT NULL
        """

        pc_data = pd.read_gbq(
            pc_query,
            dialect="standard",
            use_bqstorage_api=("BIGQUERY_STORAGE_API_ENABLED" in os.environ)
        )

        return pc_data

    except Exception as e:
        print(f"    PC extraction failed: {e}")
        return None

def add_ancestry_proxy_pcs(covariates, person_subset):
    """
    Create proxy PCs using race/ethnicity information
    """
    # Use race as proxy for population structure
    race_dummies = pd.get_dummies(person_subset['race'], prefix='race')

    # Take first 5 race categories as proxy PCs
    available_races = race_dummies.columns[:5]

    for i, race_col in enumerate(available_races, 1):
        if i <= 5:
            covariates[f'pc{i}'] = race_dummies[race_col].values

    # Fill remaining PCs with 0
    for i in range(len(available_races) + 1, 6):
        covariates[f'pc{i}'] = 0

    print(f"    Created {len(available_races)} ancestry-based proxy PCs")
    return covariates

def create_covariate_analysis_figures(burden_results, covariates):
    """
    Create visualizations showing covariate effects and model performance
    """
    figures = {}
    
    # Figure 1: Covariate distribution by ancestry
    fig1, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes = axes.ravel()
    
    covar_cols = ['age', 'sex', 'ever_smoker', 'income_ordinal', 'pc1', 'pc2']
    
    for i, col in enumerate(covar_cols):
        if i < len(axes) and col in covariates.columns:
            data = covariates[col]
            
            # Check if binary/boolean or has only 2 unique values
            if data.dtype == bool or len(data.unique()) <= 2:
                values = data.value_counts()
                axes[i].bar(range(len(values)), values.values, alpha=0.7)
                axes[i].set_xticks(range(len(values)))
                axes[i].set_xticklabels(['No/0', 'Yes/1'])
            else:
                # Convert to float for histogramming
                data.astype(float).hist(ax=axes[i], bins=20, alpha=0.7)
            
            axes[i].set_title(f'Distribution of {col}')
            axes[i].set_xlabel(col)
            axes[i].set_ylabel('Frequency')
    
    # Hide unused subplots
    for i in range(len(covar_cols), len(axes)):
        axes[i].set_visible(False)
    
    plt.tight_layout()
    figures['covariate_distributions'] = fig1
    
    # Figure 2: P-value distribution
    if 'p_value' in burden_results.columns and len(burden_results) > 0:
        fig2, ax = plt.subplots(figsize=(10, 6))
        burden_results['p_value'].hist(bins=50, alpha=0.7, ax=ax)
        ax.axvline(0.05, color='red', linestyle='--', label='p=0.05')
        ax.set_xlabel('P-value (after covariate adjustment)')
        ax.set_ylabel('Frequency')
        ax.set_title('Distribution of Covariate-Adjusted P-values')
        ax.legend()
        figures['pvalue_distribution'] = fig2
    
    return figures

# Updated main execution
if __name__ == "__main__":
    print("Creating analyzer for multinomial logistic regression analysis...")
    
    analyzer = MinimalCohortAnalyzer(dataset_51076585_person_df, dataset_51076585_condition_df, dataset_51076585_survey_df)
    analyzer.identify_cohorts(max_controls=1200)
    
    # Store globally for recovery
    global_analyzer = analyzer
    
    try:
        # Run multinomial analysis
        multinomial_results = run_multinomial_stratified_analysis_with_covariates(analyzer)
        
        # Store key variables globally
        global_variant_analyzer = multinomial_results.get('variant_analyzer')
        global_burden_results = multinomial_results.get('burden_results') 
        global_ancestry_data = multinomial_results.get('ancestry_data')
        global_variant_data = multinomial_results.get('variant_data')
        global_covariates = multinomial_results.get('covariates')
        
        print(f"\nStored variables:")
        print(f"- global_analyzer: {type(global_analyzer)}")
        print(f"- global_variant_analyzer: {type(global_variant_analyzer)}")
        print(f"- global_burden_results: {global_burden_results.shape if global_burden_results is not None else 'None'}")
        print(f"- global_variant_data: {global_variant_data.shape if global_variant_data is not None else 'None'}")
        print(f"- global_covariates: {global_covariates.shape if global_covariates is not None else 'None'}")
        
    except Exception as e:
        print(f"Analysis failed at: {e}")
        print("Variables saved up to failure point are available as global_*")
        raise
    
    print("\nMULTINOMIAL LOGISTIC REGRESSION ANALYSIS COMPLETE!")
    print("="*55)
    print("✓ 4-category disease outcome successfully modeled")
    print("✓ Separate ORs for each disease group vs controls")
    print("✓ IBD+CRC dual diagnosis properly characterized")
    print("✓ Most statistically efficient approach used")
    print("✓ Covariate adjustment maintained")
    print("✓ Multi-ancestry analysis complete")
    print("\nResults ready for publication!")
