dataset_51076585_person_sql = """
    SELECT
        person.person_id,
        person.gender_concept_id,
        p_gender_concept.concept_name as gender,
        person.birth_datetime as date_of_birth,
        person.race_concept_id,
        p_race_concept.concept_name as race,
        person.ethnicity_concept_id,
        p_ethnicity_concept.concept_name as ethnicity,
        person.sex_at_birth_concept_id,
        p_sex_at_birth_concept.concept_name as sex_at_birth,
        person.self_reported_category_concept_id,
        p_self_reported_category_concept.concept_name as self_reported_category 
    FROM
        `""" + os.environ["WORKSPACE_CDR"] + """.person` person 
    LEFT JOIN
        `""" + os.environ["WORKSPACE_CDR"] + """.concept` p_gender_concept 
            ON person.gender_concept_id = p_gender_concept.concept_id 
    LEFT JOIN
        `""" + os.environ["WORKSPACE_CDR"] + """.concept` p_race_concept 
            ON person.race_concept_id = p_race_concept.concept_id 
    LEFT JOIN
        `""" + os.environ["WORKSPACE_CDR"] + """.concept` p_ethnicity_concept 
            ON person.ethnicity_concept_id = p_ethnicity_concept.concept_id 
    LEFT JOIN
        `""" + os.environ["WORKSPACE_CDR"] + """.concept` p_sex_at_birth_concept 
            ON person.sex_at_birth_concept_id = p_sex_at_birth_concept.concept_id 
    LEFT JOIN
        `""" + os.environ["WORKSPACE_CDR"] + """.concept` p_self_reported_category_concept 
            ON person.self_reported_category_concept_id = p_self_reported_category_concept.concept_id  
    WHERE
        person.PERSON_ID IN (SELECT
            distinct person_id  
        FROM
            `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_person` cb_search_person  
        WHERE
            cb_search_person.person_id IN (SELECT
                person_id 
            FROM
                `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_person` p 
            WHERE
                has_whole_genome_variant = 1 ) 
            AND cb_search_person.person_id IN (SELECT
                criteria.person_id 
            FROM
                (SELECT
                    DISTINCT person_id, entry_date, concept_id 
                FROM
                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                WHERE
                    (concept_id IN(SELECT
                        DISTINCT c.concept_id 
                    FROM
                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                    JOIN
                        (SELECT
                            CAST(cr.id as string) AS id       
                        FROM
                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                        WHERE
                            concept_id IN (1569619, 1569610)       
                            AND full_text LIKE '%_rank1]%'      ) a 
                            ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                            OR c.path LIKE CONCAT('%.', a.id) 
                            OR c.path LIKE CONCAT(a.id, '.%') 
                            OR c.path = a.id) 
                    WHERE
                        is_standard = 0 
                        AND is_selectable = 1) 
                    AND is_standard = 0 )) criteria ) 
            AND cb_search_person.person_id NOT IN (SELECT
                criteria.person_id 
            FROM
                (SELECT
                    DISTINCT person_id, entry_date, concept_id 
                FROM
                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                WHERE
                    person_id IN (SELECT
                        person_id 
                    FROM
                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                    WHERE
                        concept_id IN(SELECT
                            DISTINCT c.concept_id 
                        FROM
                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                        JOIN
                            (SELECT
                                CAST(cr.id as string) AS id       
                            FROM
                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                            WHERE
                                concept_id IN (4248251, 4198567)       
                                AND full_text LIKE '%_rank1]%'      ) a 
                                ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                OR c.path LIKE CONCAT('%.', a.id) 
                                OR c.path LIKE CONCAT(a.id, '.%') 
                                OR c.path = a.id) 
                        WHERE
                            is_standard = 1 
                            AND is_selectable = 1) 
                        AND is_standard = 1 
                    UNION
                    DISTINCT SELECT
                        person_id 
                    FROM
                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                    WHERE
                        concept_id IN(SELECT
                            DISTINCT c.concept_id 
                        FROM
                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                        JOIN
                            (SELECT
                                CAST(cr.id as string) AS id       
                            FROM
                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                            WHERE
                                concept_id IN (37200612, 35208833, 35208401)       
                                AND full_text LIKE '%_rank1]%'      ) a 
                                ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                OR c.path LIKE CONCAT('%.', a.id) 
                                OR c.path LIKE CONCAT(a.id, '.%') 
                                OR c.path = a.id) 
                        WHERE
                            is_standard = 0 
                            AND is_selectable = 1) 
                        AND is_standard = 0 )) criteria )  
                UNION
                DISTINCT SELECT
                    distinct person_id  
                FROM
                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_person` cb_search_person  
                WHERE
                    cb_search_person.person_id IN (SELECT
                        person_id 
                    FROM
                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_person` p 
                    WHERE
                        has_whole_genome_variant = 1 ) 
                    AND cb_search_person.person_id IN (SELECT
                        criteria.person_id 
                    FROM
                        (SELECT
                            DISTINCT person_id, entry_date, concept_id 
                        FROM
                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                        WHERE
                            (concept_id IN(SELECT
                                DISTINCT c.concept_id 
                            FROM
                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                            JOIN
                                (SELECT
                                    CAST(cr.id as string) AS id       
                                FROM
                                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                                WHERE
                                    concept_id IN (35206140, 35206141, 1567477)       
                                    AND full_text LIKE '%_rank1]%'      ) a 
                                    ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                    OR c.path LIKE CONCAT('%.', a.id) 
                                    OR c.path LIKE CONCAT(a.id, '.%') 
                                    OR c.path = a.id) 
                            WHERE
                                is_standard = 0 
                                AND is_selectable = 1) 
                            AND is_standard = 0 )) criteria ) 
                    AND cb_search_person.person_id NOT IN (SELECT
                        criteria.person_id 
                    FROM
                        (SELECT
                            DISTINCT person_id, entry_date, concept_id 
                        FROM
                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                        WHERE
                            person_id IN (SELECT
                                person_id 
                            FROM
                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                            WHERE
                                concept_id IN(SELECT
                                    DISTINCT c.concept_id 
                                FROM
                                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                                JOIN
                                    (SELECT
                                        CAST(cr.id as string) AS id       
                                    FROM
                                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                                    WHERE
                                        concept_id IN (4248251, 4198567)       
                                        AND full_text LIKE '%_rank1]%'      ) a 
                                        ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                        OR c.path LIKE CONCAT('%.', a.id) 
                                        OR c.path LIKE CONCAT(a.id, '.%') 
                                        OR c.path = a.id) 
                                WHERE
                                    is_standard = 1 
                                    AND is_selectable = 1) 
                                AND is_standard = 1 
                            UNION
                            DISTINCT SELECT
                                person_id 
                            FROM
                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                            WHERE
                                concept_id IN(SELECT
                                    DISTINCT c.concept_id 
                                FROM
                                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                                JOIN
                                    (SELECT
                                        CAST(cr.id as string) AS id       
                                    FROM
                                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                                    WHERE
                                        concept_id IN (37200612, 35208833, 35208401)       
                                        AND full_text LIKE '%_rank1]%'      ) a 
                                        ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                        OR c.path LIKE CONCAT('%.', a.id) 
                                        OR c.path LIKE CONCAT(a.id, '.%') 
                                        OR c.path = a.id) 
                                WHERE
                                    is_standard = 0 
                                    AND is_selectable = 1) 
                                AND is_standard = 0 )) criteria ) )"""

dataset_51076585_person_df = pandas.read_gbq(
    dataset_51076585_person_sql,
    dialect="standard",
    use_bqstorage_api=("BIGQUERY_STORAGE_API_ENABLED" in os.environ),
    progress_bar_type="tqdm_notebook")

dataset_51076585_person_df.head(5)


import pandas
import os

# This query represents dataset "Analysis" for domain "condition" and was generated for All of Us Controlled Tier Dataset v8
dataset_51076585_condition_sql = """
    SELECT
        c_occurrence.person_id,
        c_occurrence.condition_concept_id,
        c_standard_concept.concept_name as standard_concept_name,
        c_standard_concept.concept_code as standard_concept_code,
        c_standard_concept.vocabulary_id as standard_vocabulary,
        c_occurrence.condition_start_datetime,
        c_occurrence.condition_end_datetime,
        c_occurrence.condition_type_concept_id,
        c_type.concept_name as condition_type_concept_name,
        c_occurrence.stop_reason,
        c_occurrence.visit_occurrence_id,
        visit.concept_name as visit_occurrence_concept_name,
        c_occurrence.condition_source_value,
        c_occurrence.condition_source_concept_id,
        c_source_concept.concept_name as source_concept_name,
        c_source_concept.concept_code as source_concept_code,
        c_source_concept.vocabulary_id as source_vocabulary,
        c_occurrence.condition_status_source_value,
        c_occurrence.condition_status_concept_id,
        c_status.concept_name as condition_status_concept_name 
    FROM
        ( SELECT
            * 
        FROM
            `""" + os.environ["WORKSPACE_CDR"] + """.condition_occurrence` c_occurrence 
        WHERE
            (
                condition_source_concept_id IN (SELECT
                    DISTINCT c.concept_id 
                FROM
                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                JOIN
                    (SELECT
                        CAST(cr.id as string) AS id       
                    FROM
                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                    WHERE
                        concept_id IN (1567477, 1569610, 1569613, 1569617, 1569619, 1569620, 1569622, 1569630, 1569632, 1569633, 35206130, 35206131, 35206132, 35206133, 35206134, 35206135, 35206136, 35206137, 35206138, 35206139, 35206140, 35206141, 45533598, 45533600, 45533601, 45533602, 45533605, 45533606, 45538530, 45538531, 45538532, 45538533, 45538534, 45538535, 45543315, 45543316, 45543317, 45543318, 45548159, 45548160, 45548161, 45552930, 45552931, 45552932, 45552933, 45552935, 45557653, 45557654, 45557657, 45557658, 45562489, 45562491, 45562492, 45562493, 45562494, 45567306, 45567307, 45567308, 45567309, 45567310, 45567311, 45572211, 45572212, 45572213, 45572214, 45576986, 45576987, 45576988, 45576989, 45576990, 45576991, 45581901, 45581902, 45586716, 45586717, 45586718, 45586719, 45586721, 45586722, 45586723, 45591593, 45591594, 45596325, 45596326, 45596327, 45596328, 45596330, 45596331, 45596332, 45596333, 45601172, 45601174, 45601175, 45601176, 45601177, 45601178, 45605939,
 45605940)       
                        AND full_text LIKE '%_rank1]%'      ) a 
                        ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                        OR c.path LIKE CONCAT('%.', a.id) 
                        OR c.path LIKE CONCAT(a.id, '.%') 
                        OR c.path = a.id) 
                WHERE
                    is_standard = 0 
                    AND is_selectable = 1)
            )  
            AND (
                c_occurrence.PERSON_ID IN (SELECT
                    distinct person_id  
                FROM
                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_person` cb_search_person  
                WHERE
                    cb_search_person.person_id IN (SELECT
                        person_id 
                    FROM
                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_person` p 
                    WHERE
                        has_whole_genome_variant = 1 ) 
                    AND cb_search_person.person_id IN (SELECT
                        criteria.person_id 
                    FROM
                        (SELECT
                            DISTINCT person_id, entry_date, concept_id 
                        FROM
                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                        WHERE
                            (concept_id IN(SELECT
                                DISTINCT c.concept_id 
                            FROM
                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                            JOIN
                                (SELECT
                                    CAST(cr.id as string) AS id       
                                FROM
                                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                                WHERE
                                    concept_id IN (1569619, 1569610)       
                                    AND full_text LIKE '%_rank1]%'      ) a 
                                    ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                    OR c.path LIKE CONCAT('%.', a.id) 
                                    OR c.path LIKE CONCAT(a.id, '.%') 
                                    OR c.path = a.id) 
                            WHERE
                                is_standard = 0 
                                AND is_selectable = 1) 
                            AND is_standard = 0 )) criteria ) 
                    AND cb_search_person.person_id NOT IN (SELECT
                        criteria.person_id 
                    FROM
                        (SELECT
                            DISTINCT person_id, entry_date, concept_id 
                        FROM
                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                        WHERE
                            person_id IN (SELECT
                                person_id 
                            FROM
                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                            WHERE
                                concept_id IN(SELECT
                                    DISTINCT c.concept_id 
                                FROM
                                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                                JOIN
                                    (SELECT
                                        CAST(cr.id as string) AS id       
                                    FROM
                                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                                    WHERE
                                        concept_id IN (4248251, 4198567)       
                                        AND full_text LIKE '%_rank1]%'      ) a 
                                        ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                        OR c.path LIKE CONCAT('%.', a.id) 
                                        OR c.path LIKE CONCAT(a.id, '.%') 
                                        OR c.path = a.id) 
                                WHERE
                                    is_standard = 1 
                                    AND is_selectable = 1) 
                                AND is_standard = 1 
                            UNION
                            DISTINCT SELECT
                                person_id 
                            FROM
                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                            WHERE
                                concept_id IN(SELECT
                                    DISTINCT c.concept_id 
                                FROM
                                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                                JOIN
                                    (SELECT
                                        CAST(cr.id as string) AS id       
                                    FROM
                                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                                    WHERE
                                        concept_id IN (37200612, 35208833, 35208401)       
                                        AND full_text LIKE '%_rank1]%'      ) a 
                                        ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                        OR c.path LIKE CONCAT('%.', a.id) 
                                        OR c.path LIKE CONCAT(a.id, '.%') 
                                        OR c.path = a.id) 
                                WHERE
                                    is_standard = 0 
                                    AND is_selectable = 1) 
                                AND is_standard = 0 )) criteria )  
                        UNION
                        DISTINCT SELECT
                            distinct person_id  
                        FROM
                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_person` cb_search_person  
                        WHERE
                            cb_search_person.person_id IN (SELECT
                                person_id 
                            FROM
                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_person` p 
                            WHERE
                                has_whole_genome_variant = 1 ) 
                            AND cb_search_person.person_id IN (SELECT
                                criteria.person_id 
                            FROM
                                (SELECT
                                    DISTINCT person_id, entry_date, concept_id 
                                FROM
                                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                                WHERE
                                    (concept_id IN(SELECT
                                        DISTINCT c.concept_id 
                                    FROM
                                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                                    JOIN
                                        (SELECT
                                            CAST(cr.id as string) AS id       
                                        FROM
                                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                                        WHERE
                                            concept_id IN (35206140, 35206141, 1567477)       
                                            AND full_text LIKE '%_rank1]%'      ) a 
                                            ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                            OR c.path LIKE CONCAT('%.', a.id) 
                                            OR c.path LIKE CONCAT(a.id, '.%') 
                                            OR c.path = a.id) 
                                    WHERE
                                        is_standard = 0 
                                        AND is_selectable = 1) 
                                    AND is_standard = 0 )) criteria ) 
                            AND cb_search_person.person_id NOT IN (SELECT
                                criteria.person_id 
                            FROM
                                (SELECT
                                    DISTINCT person_id, entry_date, concept_id 
                                FROM
                                    `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                                WHERE
                                    person_id IN (SELECT
                                        person_id 
                                    FROM
                                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                                    WHERE
                                        concept_id IN(SELECT
                                            DISTINCT c.concept_id 
                                        FROM
                                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                                        JOIN
                                            (SELECT
                                                CAST(cr.id as string) AS id       
                                            FROM
                                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                                            WHERE
                                                concept_id IN (4248251, 4198567)       
                                                AND full_text LIKE '%_rank1]%'      ) a 
                                                ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                                OR c.path LIKE CONCAT('%.', a.id) 
                                                OR c.path LIKE CONCAT(a.id, '.%') 
                                                OR c.path = a.id) 
                                        WHERE
                                            is_standard = 1 
                                            AND is_selectable = 1) 
                                        AND is_standard = 1 
                                    UNION
                                    DISTINCT SELECT
                                        person_id 
                                    FROM
                                        `""" + os.environ["WORKSPACE_CDR"] + """.cb_search_all_events` 
                                    WHERE
                                        concept_id IN(SELECT
                                            DISTINCT c.concept_id 
                                        FROM
                                            `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` c 
                                        JOIN
                                            (SELECT
                                                CAST(cr.id as string) AS id       
                                            FROM
                                                `""" + os.environ["WORKSPACE_CDR"] + """.cb_criteria` cr       
                                            WHERE
                                                concept_id IN (37200612, 35208833, 35208401)       
                                                AND full_text LIKE '%_rank1]%'      ) a 
                                                ON (c.path LIKE CONCAT('%.', a.id, '.%') 
                                                OR c.path LIKE CONCAT('%.', a.id) 
                                                OR c.path LIKE CONCAT(a.id, '.%') 
                                                OR c.path = a.id) 
                                        WHERE
                                            is_standard = 0 
                                            AND is_selectable = 1) 
                                        AND is_standard = 0 )) criteria ) )
                                )
                            ) c_occurrence 
                        LEFT JOIN
                            `""" + os.environ["WORKSPACE_CDR"] + """.concept` c_standard_concept 
                                ON c_occurrence.condition_concept_id = c_standard_concept.concept_id 
                        LEFT JOIN
                            `""" + os.environ["WORKSPACE_CDR"] + """.concept` c_type 
                                ON c_occurrence.condition_type_concept_id = c_type.concept_id 
                        LEFT JOIN
                            `""" + os.environ["WORKSPACE_CDR"] + """.visit_occurrence` v 
                                ON c_occurrence.visit_occurrence_id = v.visit_occurrence_id 
                        LEFT JOIN
                            `""" + os.environ["WORKSPACE_CDR"] + """.concept` visit 
                                ON v.visit_concept_id = visit.concept_id 
                        LEFT JOIN
                            `""" + os.environ["WORKSPACE_CDR"] + """.concept` c_source_concept 
                                ON c_occurrence.condition_source_concept_id = c_source_concept.concept_id 
                        LEFT JOIN
                            `""" + os.environ["WORKSPACE_CDR"] + """.concept` c_status 
                                ON c_occurrence.condition_status_concept_id = c_status.concept_id"""

dataset_51076585_condition_df = pandas.read_gbq(
    dataset_51076585_condition_sql,
    dialect="standard",
    use_bqstorage_api=("BIGQUERY_STORAGE_API_ENABLED" in os.environ),
    progress_bar_type="tqdm_notebook")

dataset_51076585_condition_df.head(5)


%env DATASET_51076585_VCF_DIR="WORKSPACE_STORAGE_VCF_DIRECTORY_GOES_HERE"


import os
import subprocess

# The extraction workflow outputs a manifest file upon completion.
manifest_file = os.environ['DATASET_51076585_VCF_DIR'] + '/manifest.txt'

assert subprocess.run(['gsutil', '-q', 'stat', manifest_file]).returncode == 0, (
  "!" * 100 + "\n\n" +
  "VCF extraction has not completed.\n" +
  "Please monitor the extraction sidepanel for completion before continuing.\n\n" +
  "!" * 100
)

print("VCF extraction has completed, continuing")


try:
    import pyspark
except ModuleNotFoundError:
    print("!" * 100 + "\n\n"
          "In the Researcher Workbench, Hail can only be used on a Dataproc cluster.\n"
          "Please use the 'Cloud Analysis Environment' side panel to update your runtime compute type.\n\n" +
          "!" * 100)

# Initialize Hail
import hail as hl
import os
from hail.plot import show

hl.init(default_reference='GRCh38')
hl.plot.output_notebook()

# Create Hail Matrix table
# This can take a few hours for a dataset with hundreds of participants
workspace_bucket = os.environ['WORKSPACE_BUCKET']
vcf_dir = os.environ['DATASET_51076585_VCF_DIR']
hail_matrix_table_gcs = f'{workspace_bucket}/dataset_51076585.mt'
hl.import_vcf(f'{vcf_dir}/*.vcf.gz', force_bgz=True, array_elements_required=False).write(hail_matrix_table_gcs)

mt_51076585 = hl.read_matrix_table(hail_matrix_table_gcs)

mt_51076585.rows().select().show(5)

import pandas as pd
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Set publication-ready plotting style
plt.style.use('default')
sns.set_style("whitegrid")
sns.set_palette("husl")
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 12
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['xtick.labelsize'] = 11
plt.rcParams['ytick.labelsize'] = 11

class CohortAnalyzer:
    """
    Analyzes All of Us dataset to characterize IBD, CRC, and dual-diagnosis cohorts
    """
    
    def __init__(self, person_df, condition_df, survey_df=None):
        """
        Initialize with person, condition, and optional survey dataframes
        """
        self.person_df = person_df.copy()
        self.condition_df = condition_df.copy()
        self.survey_df = survey_df.copy() if survey_df is not None else None
        self.cohorts = {}
        
    def clean_demographic_data(self):
        """
        Clean and prepare demographic data for analysis
        """
        # Calculate age from birth_datetime - handle timezone issues
        current_date = pd.Timestamp.now().tz_localize(None)  # Make timezone-naive
        self.person_df['date_of_birth'] = pd.to_datetime(self.person_df['date_of_birth']).dt.tz_localize(None)
        self.person_df['age'] = (current_date - self.person_df['date_of_birth']).dt.days / 365.25
        self.person_df['age'] = self.person_df['age'].round(1)
        
        # Create age groups
        self.person_df['age_group'] = pd.cut(
            self.person_df['age'], 
            bins=[0, 18, 35, 50, 65, 100], 
            labels=['<18', '18-34', '35-49', '50-64', '65+'],
            include_lowest=True
        )
        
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
        
        if smoking_data is not None:
            self.person_df = self.person_df.merge(smoking_data, on='person_id', how='left')
        
        return self.person_df
    
    def process_survey_data(self):
        """
        Process survey data to extract income and smoking status using specific concept IDs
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
        
        # Show the question text for verification
        if 'question' in concept_responses.columns:
            unique_questions = concept_responses['question'].unique()
            if len(unique_questions) > 0:
                print(f"{response_type.capitalize()} question: {unique_questions[0]}")
        
        # Show answer distribution
        answer_counts = concept_responses['answer'].value_counts()
        print(f"{response_type.capitalize()} answer distribution:")
        for answer, count in answer_counts.head(10).items():
            print(f"  {answer}: {count}")
        
        # Get most recent response per person (in case of multiple surveys)
        latest_responses = concept_responses.groupby('person_id').agg({
            'survey_datetime': 'max',
            'answer': 'last',
            'question': 'last'
        }).reset_index()
        
        # Categorize responses based on type
        if response_type == 'income':
            latest_responses['income_category'] = latest_responses['answer'].apply(
                self._categorize_income_exact
            )
            
            # Debug: Show categorization results
            categorization_counts = latest_responses['income_category'].value_counts()
            print(f"Income categorization results:")
            for category, count in categorization_counts.items():
                print(f"  {category}: {count}")
            
            return latest_responses[['person_id', 'income_category']].rename(
                columns={'income_category': 'household_income'}
            )
        
        elif response_type == 'smoking':
            latest_responses['smoking_status'] = latest_responses['answer'].apply(
                self._categorize_smoking_exact
            )
            
            # Debug: Show categorization results
            categorization_counts = latest_responses['smoking_status'].value_counts()
            print(f"Smoking categorization results:")
            for category, count in categorization_counts.items():
                print(f"  {category}: {count}")
            
            return latest_responses[['person_id', 'smoking_status']]
        
        return None
    
    def _categorize_income_exact(self, income_response):
        """
        Categorize income responses using exact All of Us answer formats
        """
        if pd.isna(income_response):
            return 'Unknown'
        
        income_str = str(income_response).strip()
        
        # Map exact All of Us income responses to standard categories
        # Based on the actual format seen in your data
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
        
        # Map exact All of Us smoking responses to standard categories
        # Updated to match actual format in your data
        smoking_mapping = {
            '100 Cigs Lifetime: Yes': 'Ever smoker',
            '100 Cigs Lifetime: No': 'Never smoker',
            'PMI: Dont Know': 'Unknown',  # Note: no apostrophe in "Dont"
            'PMI: Prefer Not To Answer': 'Prefer not to answer',
            'PMI: Skip': 'Prefer not to answer'
        }
        
        return smoking_mapping.get(smoking_str, 'Unknown')
    
    def identify_condition_cohorts(self):
        """
        Identify IBD, CRC, and dual-diagnosis patients using ICD codes
        """
        # Define ICD code patterns for IBD and CRC (including child categories)
        ibd_icd_codes = [
            'K50',  # Crohn's disease [regional enteritis]
            'K51'   # Ulcerative colitis
        ]
        
        crc_icd_codes = [
            'C18',  # Malignant neoplasm of colon
            'C19',  # Malignant neoplasm of rectosigmoid junction  
            'C20'   # Malignant neoplasm of rectum
        ]
        
        # Get both standard and source concept codes
        condition_codes = self.condition_df[['person_id', 'standard_concept_code', 'source_concept_code']].copy()
        condition_codes['standard_concept_code'] = condition_codes['standard_concept_code'].fillna('')
        condition_codes['source_concept_code'] = condition_codes['source_concept_code'].fillna('')
        
        # Create a combined code column for matching
        condition_codes['all_codes'] = (condition_codes['standard_concept_code'] + '|' + 
                                       condition_codes['source_concept_code']).str.upper()
        
        # Identify IBD patients using ICD code patterns
        ibd_pattern = '|'.join([f'{code}' for code in ibd_icd_codes])
        ibd_mask = condition_codes['all_codes'].str.contains(ibd_pattern, na=False, regex=True)
        ibd_patients = set(condition_codes[ibd_mask]['person_id'].unique())
        
        # Identify CRC patients using ICD code patterns  
        crc_pattern = '|'.join([f'{code}' for code in crc_icd_codes])
        crc_mask = condition_codes['all_codes'].str.contains(crc_pattern, na=False, regex=True)
        crc_patients = set(condition_codes[crc_mask]['person_id'].unique())
        
        # Create cohort assignments
        all_patients = set(self.person_df['person_id'].unique())
        
        self.cohorts = {
            'ibd_only': ibd_patients - crc_patients,
            'crc_only': crc_patients - ibd_patients,
            'both_ibd_crc': ibd_patients & crc_patients,
            'neither': all_patients - (ibd_patients | crc_patients),
            'any_ibd': ibd_patients,
            'any_crc': crc_patients
        }
        
        # Debug information
        print(f"Debug: Found {len(ibd_patients)} IBD patients")
        print(f"Debug: Found {len(crc_patients)} CRC patients") 
        print(f"Debug: Found {len(self.cohorts['both_ibd_crc'])} patients with both")
        print(f"Debug: Found {len(self.cohorts['neither'])} patients with neither")
        
        # Show some examples of matched codes for verification
        if len(ibd_patients) > 0:
            ibd_examples = condition_codes[ibd_mask][['standard_concept_code', 'source_concept_code']].drop_duplicates().head(3)
            print(f"Debug: IBD code examples:\n{ibd_examples}")
        
        if len(crc_patients) > 0:
            crc_examples = condition_codes[crc_mask][['standard_concept_code', 'source_concept_code']].drop_duplicates().head(3)
            print(f"Debug: CRC code examples:\n{crc_examples}")
        
        return self.cohorts
    
    def add_cohort_labels(self):
        """
        Add cohort labels to person dataframe
        """
        # Initialize cohort column
        self.person_df['cohort'] = 'Neither'
        
        # Assign cohort labels
        self.person_df.loc[
            self.person_df['person_id'].isin(self.cohorts['ibd_only']), 'cohort'
        ] = 'IBD Only'
        
        self.person_df.loc[
            self.person_df['person_id'].isin(self.cohorts['crc_only']), 'cohort'
        ] = 'CRC Only'
        
        self.person_df.loc[
            self.person_df['person_id'].isin(self.cohorts['both_ibd_crc']), 'cohort'
        ] = 'IBD + CRC'
        
        return self.person_df
    
    def generate_cohort_summary(self):
        """
        Generate basic cohort size summary
        """
        summary = {
            'Total Patients': len(self.person_df),
            'IBD Only': len(self.cohorts['ibd_only']),
            'CRC Only': len(self.cohorts['crc_only']),
            'Both IBD & CRC': len(self.cohorts['both_ibd_crc']),
            'Neither Condition': len(self.cohorts['neither'])
        }
        
        # Calculate percentages in a separate dictionary
        total = summary['Total Patients']
        percentage_summary = {}
        for key, value in summary.items():
            if key != 'Total Patients':
                pct = (value / total) * 100
                percentage_summary[f'{key} (%)'] = round(pct, 2)
        
        # Combine both dictionaries
        combined_summary = {**summary, **percentage_summary}
        
        return pd.DataFrame([combined_summary]).T.rename(columns={0: 'Count'})
    
    def generate_demographic_summary(self):
        """
        Generate demographic summary statistics by cohort
        """
        # Prepare data
        df = self.person_df[self.person_df['cohort'] != 'Neither'].copy()
        
        summary_stats = {}
        
        # Age statistics
        age_summary = df.groupby('cohort')['age'].agg([
            'count', 'mean', 'std', 'median', 'min', 'max'
        ]).round(2)
        age_summary.columns = [f'age_{col}' for col in age_summary.columns]
        summary_stats['age'] = age_summary
        
        # Gender distribution
        gender_summary = pd.crosstab(df['cohort'], df['gender'], normalize='index') * 100
        gender_summary = gender_summary.round(2)
        summary_stats['gender'] = gender_summary
        
        # Race distribution
        race_summary = pd.crosstab(df['cohort'], df['race'], normalize='index') * 100
        race_summary = race_summary.round(2)
        summary_stats['race'] = race_summary
        
        # Age group distribution
        age_group_summary = pd.crosstab(df['cohort'], df['age_group'], normalize='index') * 100
        age_group_summary = age_group_summary.round(2)
        summary_stats['age_groups'] = age_group_summary
        
        # Income distribution (if available)
        if 'household_income' in df.columns:
            # Filter out missing/unknown values for cleaner analysis
            income_df = df[df['household_income'].notna() & 
                          (df['household_income'] != 'Unknown')].copy()
            if len(income_df) > 0:
                income_summary = pd.crosstab(income_df['cohort'], income_df['household_income'], normalize='index') * 100
                income_summary = income_summary.round(2)
                summary_stats['income'] = income_summary
        
        # Smoking status distribution (if available)
        if 'smoking_status' in df.columns:
            # Filter out missing/unknown values for cleaner analysis
            smoking_df = df[df['smoking_status'].notna() & 
                           (df['smoking_status'] != 'Unknown')].copy()
            if len(smoking_df) > 0:
                smoking_summary = pd.crosstab(smoking_df['cohort'], smoking_df['smoking_status'], normalize='index') * 100
                smoking_summary = smoking_summary.round(2)
                summary_stats['smoking'] = smoking_summary
        
        return summary_stats
    
    def generate_condition_summary(self):
        """
        Generate condition-specific summary statistics
        """
        # Merge condition data with cohort assignments
        condition_cohort = self.condition_df.merge(
            self.person_df[['person_id', 'cohort']], 
            on='person_id', 
            how='inner'
        )
        
        # Filter to relevant cohorts
        relevant_cohorts = ['IBD Only', 'CRC Only', 'IBD + CRC']
        condition_cohort = condition_cohort[
            condition_cohort['cohort'].isin(relevant_cohorts)
        ]
        
        # Count conditions per patient by cohort
        conditions_per_patient = condition_cohort.groupby(['cohort', 'person_id']).size()
        condition_stats = conditions_per_patient.groupby('cohort').agg([
            'count', 'mean', 'std', 'median', 'min', 'max'
        ]).round(2)
        condition_stats.columns = [f'conditions_{col}' for col in condition_stats.columns]
        
        # Most common conditions by cohort
        top_conditions = {}
        for cohort in relevant_cohorts:
            cohort_conditions = condition_cohort[condition_cohort['cohort'] == cohort]
            top_5 = cohort_conditions['standard_concept_name'].value_counts().head(5)
            top_conditions[cohort] = top_5
        
        return self.condition_df, top_conditions
    
    def analyze_disease_timing_and_subtypes(self):
        """
        Analyze disease timing, subtypes, and staging characteristics
        """
        # Prepare condition data with timing - handle timezone issues
        condition_timing = self.condition_df.copy()
        condition_timing['condition_start_datetime'] = pd.to_datetime(
            condition_timing['condition_start_datetime']
        ).dt.tz_localize(None)  # Make timezone-naive
        
        # Merge with person data to get birth dates
        condition_timing = condition_timing.merge(
            self.person_df[['person_id', 'date_of_birth']], 
            on='person_id', 
            how='left'
        )
        
        # Ensure date_of_birth is also timezone-naive
        condition_timing['date_of_birth'] = pd.to_datetime(
            condition_timing['date_of_birth']
        ).dt.tz_localize(None)
        
        # Calculate age at diagnosis
        condition_timing['age_at_diagnosis'] = (
            condition_timing['condition_start_datetime'] - condition_timing['date_of_birth']
        ).dt.days / 365.25
        
        # Get codes for analysis
        condition_timing['all_codes'] = (
            condition_timing['standard_concept_code'].fillna('') + '|' + 
            condition_timing['source_concept_code'].fillna('')
        ).str.upper()
        
        # IBD analysis
        ibd_timing = self._analyze_ibd_timing_and_subtypes(condition_timing)
        
        # CRC analysis  
        crc_timing = self._analyze_crc_timing_and_staging(condition_timing)
        
        # Combined analysis for dual diagnosis patients
        dual_analysis = self._analyze_dual_diagnosis_timing(condition_timing)
        
        return {
            'ibd_analysis': ibd_timing,
            'crc_analysis': crc_timing,
            'dual_diagnosis_analysis': dual_analysis
        }
    
    def _analyze_ibd_timing_and_subtypes(self, condition_timing):
        """
        Analyze IBD timing and subtypes (Crohn's vs UC)
        """
        # Define subtype patterns
        crohns_pattern = 'K50'
        uc_pattern = 'K51'
        
        # Identify IBD diagnoses
        crohns_mask = condition_timing['all_codes'].str.contains(crohns_pattern, na=False)
        uc_mask = condition_timing['all_codes'].str.contains(uc_pattern, na=False)
        ibd_mask = crohns_mask | uc_mask
        
        ibd_diagnoses = condition_timing[ibd_mask].copy()
        
        if len(ibd_diagnoses) == 0:
            return {'no_data': True}
        
        # First IBD diagnosis per patient
        first_ibd = ibd_diagnoses.groupby('person_id').agg({
            'condition_start_datetime': 'min',
            'age_at_diagnosis': 'min'
        }).reset_index()
        first_ibd.columns = ['person_id', 'first_ibd_date', 'age_at_first_ibd']
        
        # Determine IBD subtype for each patient
        patient_subtypes = []
        for person_id in first_ibd['person_id'].unique():
            patient_conditions = ibd_diagnoses[ibd_diagnoses['person_id'] == person_id]
            
            has_crohns = patient_conditions['all_codes'].str.contains(crohns_pattern, na=False).any()
            has_uc = patient_conditions['all_codes'].str.contains(uc_pattern, na=False).any()
            
            if has_crohns and has_uc:
                subtype = 'Both/Unclassified'
            elif has_crohns:
                subtype = "Crohn's Disease"
            elif has_uc:
                subtype = 'Ulcerative Colitis'
            else:
                subtype = 'Other IBD'
            
            patient_subtypes.append({
                'person_id': person_id,
                'ibd_subtype': subtype
            })
        
        subtype_df = pd.DataFrame(patient_subtypes)
        first_ibd = first_ibd.merge(subtype_df, on='person_id', how='left')
        
        # Summary statistics
        age_stats = first_ibd['age_at_first_ibd'].describe()
        subtype_dist = first_ibd['ibd_subtype'].value_counts(normalize=True) * 100
        
        return {
            'first_diagnosis_ages': first_ibd,
            'age_statistics': age_stats,
            'subtype_distribution': subtype_dist,
            'subtype_counts': first_ibd['ibd_subtype'].value_counts()
        }
    
    def _analyze_crc_timing_and_staging(self, condition_timing):
        """
        Analyze CRC timing and attempt to identify staging information
        """
        # Define CRC patterns
        crc_pattern = 'C18|C19|C20'
        
        # Look for staging patterns in condition names
        stage_patterns = {
            'Stage I': r'stage\s*i\b|t1|t2',
            'Stage II': r'stage\s*ii\b|t3', 
            'Stage III': r'stage\s*iii\b|t4.*n1|n1',
            'Stage IV': r'stage\s*iv\b|metasta|m1',
            'Advanced': r'advanced|spread|distant'
        }
        
        # Identify CRC diagnoses
        crc_mask = condition_timing['all_codes'].str.contains(crc_pattern, na=False)
        crc_diagnoses = condition_timing[crc_mask].copy()
        
        if len(crc_diagnoses) == 0:
            return {'no_data': True}
        
        # First CRC diagnosis per patient
        first_crc = crc_diagnoses.groupby('person_id').agg({
            'condition_start_datetime': 'min',
            'age_at_diagnosis': 'min'
        }).reset_index()
        first_crc.columns = ['person_id', 'first_crc_date', 'age_at_first_crc']
        
        # Attempt to identify staging information
        staging_info = []
        for person_id in first_crc['person_id'].unique():
            patient_conditions = condition_timing[condition_timing['person_id'] == person_id]
            
            # Search condition names for staging information
            condition_text = ' '.join(patient_conditions['standard_concept_name'].fillna('').str.lower())
            
            stage = 'Unknown'
            for stage_name, pattern in stage_patterns.items():
                if pd.Series([condition_text]).str.contains(pattern, case=False, regex=True).iloc[0]:
                    stage = stage_name
                    break
            
            staging_info.append({
                'person_id': person_id,
                'cancer_stage': stage
            })
        
        staging_df = pd.DataFrame(staging_info)
        first_crc = first_crc.merge(staging_df, on='person_id', how='left')
        
        # Determine anatomical location
        location_info = []
        location_patterns = {
            'Colon': 'C18',
            'Rectosigmoid': 'C19', 
            'Rectum': 'C20'
        }
        
        for person_id in first_crc['person_id'].unique():
            patient_crc = crc_diagnoses[crc_diagnoses['person_id'] == person_id]
            
            location = 'Multiple/Other'
            for loc_name, pattern in location_patterns.items():
                if patient_crc['all_codes'].str.contains(pattern, na=False).any():
                    location = loc_name
                    break
            
            location_info.append({
                'person_id': person_id,
                'cancer_location': location
            })
        
        location_df = pd.DataFrame(location_info)
        first_crc = first_crc.merge(location_df, on='person_id', how='left')
        
        # Summary statistics
        age_stats = first_crc['age_at_first_crc'].describe()
        stage_dist = first_crc['cancer_stage'].value_counts(normalize=True) * 100
        location_dist = first_crc['cancer_location'].value_counts(normalize=True) * 100
        
        return {
            'first_diagnosis_ages': first_crc,
            'age_statistics': age_stats,
            'stage_distribution': stage_dist,
            'stage_counts': first_crc['cancer_stage'].value_counts(),
            'location_distribution': location_dist,
            'location_counts': first_crc['cancer_location'].value_counts()
        }
    
    def _analyze_dual_diagnosis_timing(self, condition_timing):
        """
        Analyze timing between IBD and CRC diagnoses for dual diagnosis patients
        """
        # Get first diagnosis dates for IBD and CRC
        ibd_analysis = self._analyze_ibd_timing_and_subtypes(condition_timing)
        crc_analysis = self._analyze_crc_timing_and_staging(condition_timing)
        
        if ibd_analysis.get('no_data') or crc_analysis.get('no_data'):
            return {'no_data': True}
        
        # Merge IBD and CRC timing data
        ibd_timing = ibd_analysis['first_diagnosis_ages'][['person_id', 'first_ibd_date', 'age_at_first_ibd', 'ibd_subtype']]
        crc_timing = crc_analysis['first_diagnosis_ages'][['person_id', 'first_crc_date', 'age_at_first_crc', 'cancer_stage']]
        
        # Find patients with both diagnoses
        dual_patients = ibd_timing.merge(crc_timing, on='person_id', how='inner')
        
        if len(dual_patients) == 0:
            return {'no_dual_patients': True}
        
        # Calculate time interval between diagnoses
        dual_patients['time_between_diagnoses_years'] = (
            (dual_patients['first_crc_date'] - dual_patients['first_ibd_date']).dt.days / 365.25
        )
        
        # Determine diagnosis order
        dual_patients['diagnosis_order'] = dual_patients['time_between_diagnoses_years'].apply(
            lambda x: 'IBD First' if x > 0 else ('CRC First' if x < 0 else 'Same Time')
        )
        
        # Summary statistics
        time_stats = dual_patients['time_between_diagnoses_years'].abs().describe()
        order_dist = dual_patients['diagnosis_order'].value_counts(normalize=True) * 100
        
        return {
            'dual_diagnosis_data': dual_patients,
            'time_interval_statistics': time_stats,
            'diagnosis_order_distribution': order_dist,
            'diagnosis_order_counts': dual_patients['diagnosis_order'].value_counts()
        }
    
    def run_full_analysis(self):
        """
        Execute complete cohort analysis pipeline
        """
        print("Starting cohort analysis...")
        
        # Step 1: Clean demographic data
        print("Cleaning demographic data...")
        self.clean_demographic_data()
        
        # Step 1.5: Process survey data if available
        if self.survey_df is not None:
            print("Processing survey data...")
            self.process_survey_data()
        
        # Step 2: Identify cohorts
        print("Identifying condition cohorts...")
        self.identify_condition_cohorts()
        
        # Step 3: Add cohort labels
        print("Adding cohort labels...")
        self.add_cohort_labels()
        
        # Step 4: Generate summaries
        print("Generating summary statistics...")
        
        results = {
            'cohort_summary': self.generate_cohort_summary(),
            'demographic_summary': self.generate_demographic_summary(),
            'condition_summary': self.generate_condition_summary(),
            'disease_timing_analysis': self.analyze_disease_timing_and_subtypes()
        }
        
        print("Analysis complete!")
        return results

class PublicationVisualizer:
    """
    Generate publication-ready figures and tables for cohort analysis
    """
    
    def __init__(self, analyzer, results):
        self.analyzer = analyzer
        self.results = results
        self.cohort_colors = {
            'IBD Only': '#1f77b4',
            'CRC Only': '#ff7f0e', 
            'IBD + CRC': '#d62728'
        }
    
    def create_cohort_sizes_figure(self, figsize=(10, 6)):
        """
        Create cohort sizes bar plot
        """
        fig, ax = plt.subplots(figsize=figsize)
        
        # Get cohort data
        cohort_data = self.results['cohort_summary'].head(4)  # Exclude percentages
        colors = ['#1f77b4', '#ff7f0e', '#d62728', '#2ca02c']
        
        bars = ax.bar(range(len(cohort_data)), cohort_data['Count'], color=colors)
        ax.set_xlabel('Cohort')
        ax.set_ylabel('Number of Patients')
        ax.set_title('Cohort Sample Sizes', fontweight='bold', fontsize=16)
        ax.set_xticks(range(len(cohort_data)))
        ax.set_xticklabels([idx.replace(' & ', ' &\n') for idx in cohort_data.index], 
                           rotation=45, ha='right')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{int(height)}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.show()
        return fig
    
    def create_survey_characteristics_figure(self, figsize=(14, 10)):
        """
        Create income and smoking status analysis figure
        """
        demo_data = self.results['demographic_summary']
        
        # Check if survey data is available
        has_income = 'income' in demo_data
        has_smoking = 'smoking' in demo_data
        
        if not has_income and not has_smoking:
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.text(0.5, 0.5, 'No Survey Data Available\n(Income or Smoking Status)', 
                   ha='center', va='center', transform=ax.transAxes, fontsize=14)
            ax.set_title('Survey Characteristics', fontweight='bold')
            plt.show()
            return fig
        
        # Determine subplot layout
        if has_income and has_smoking:
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=figsize)
            axes = [ax1, ax2, ax3, ax4]
        elif has_income or has_smoking:
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
            axes = [ax1, ax2]
        
        current_ax = 0
        
        # Income distribution
        if has_income:
            income_data = demo_data['income']
            
            # Stacked bar chart for income
            income_data.plot(kind='bar', stacked=True, ax=axes[current_ax], 
                           color=plt.cm.RdYlBu(np.linspace(0, 1, len(income_data.columns))))
            axes[current_ax].set_xlabel('Cohort')
            axes[current_ax].set_ylabel('Percentage')
            axes[current_ax].set_title('Income Distribution by Cohort', fontweight='bold')
            axes[current_ax].legend(title='Income Level', bbox_to_anchor=(1.05, 1), 
                                   loc='upper left', fontsize=8)
            axes[current_ax].tick_params(axis='x', rotation=45)
            current_ax += 1
            
            # Income comparison across cohorts (grouped bar)
            if current_ax < len(axes):
                income_data.T.plot(kind='bar', ax=axes[current_ax], 
                                 color=list(self.cohort_colors.values()))
                axes[current_ax].set_xlabel('Income Level')
                axes[current_ax].set_ylabel('Percentage')
                axes[current_ax].set_title('Income Comparison Across Cohorts', fontweight='bold')
                axes[current_ax].legend(title='Cohort', bbox_to_anchor=(1.05, 1), loc='upper left')
                axes[current_ax].tick_params(axis='x', rotation=45)
                current_ax += 1
        
        # Smoking status distribution
        if has_smoking:
            smoking_data = demo_data['smoking']
            
            # Grouped bar chart for smoking
            smoking_data.plot(kind='bar', ax=axes[current_ax], 
                            color=plt.cm.Set2(np.linspace(0, 1, len(smoking_data.columns))))
            axes[current_ax].set_xlabel('Cohort')
            axes[current_ax].set_ylabel('Percentage')
            axes[current_ax].set_title('Smoking Status by Cohort', fontweight='bold')
            axes[current_ax].legend(title='Smoking Status', bbox_to_anchor=(1.05, 1), loc='upper left')
            axes[current_ax].tick_params(axis='x', rotation=45)
            current_ax += 1
            
            # Smoking comparison pie charts
            if current_ax < len(axes):
                # Create pie chart for overall smoking distribution
                overall_smoking = smoking_data.mean()
                colors = plt.cm.Set2(np.linspace(0, 1, len(overall_smoking)))
                wedges, texts, autotexts = axes[current_ax].pie(overall_smoking.values, 
                                                               labels=overall_smoking.index,
                                                               autopct='%1.1f%%', 
                                                               colors=colors, 
                                                               startangle=90)
                axes[current_ax].set_title('Overall Smoking Status Distribution', fontweight='bold')
        
        plt.tight_layout()
        plt.show()
        return fig
    
    def create_disease_timing_figure(self, figsize=(15, 10)):
        """
        Create comprehensive disease timing and subtype analysis figure
        """
        timing_data = self.results['disease_timing_analysis']
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=figsize)
        
        # 1. Age at first IBD diagnosis
        ibd_data = timing_data['ibd_analysis']
        if not ibd_data.get('no_data'):
            ages = ibd_data['first_diagnosis_ages']['age_at_first_ibd'].dropna()
            ax1.hist(ages, bins=20, alpha=0.7, color='#1f77b4', edgecolor='black')
            ax1.axvline(ages.mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {ages.mean():.1f} years')
            ax1.set_xlabel('Age (years)')
            ax1.set_ylabel('Number of Patients')
            ax1.set_title('Age at First IBD Diagnosis', fontweight='bold')
            ax1.legend()
        else:
            ax1.text(0.5, 0.5, 'No IBD Data Available', ha='center', va='center', transform=ax1.transAxes)
        
        # 2. Age at first CRC diagnosis
        crc_data = timing_data['crc_analysis']
        if not crc_data.get('no_data'):
            ages = crc_data['first_diagnosis_ages']['age_at_first_crc'].dropna()
            ax2.hist(ages, bins=20, alpha=0.7, color='#ff7f0e', edgecolor='black')
            ax2.axvline(ages.mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {ages.mean():.1f} years')
            ax2.set_xlabel('Age (years)')
            ax2.set_ylabel('Number of Patients')
            ax2.set_title('Age at First CRC Diagnosis', fontweight='bold')
            ax2.legend()
        else:
            ax2.text(0.5, 0.5, 'No CRC Data Available', ha='center', va='center', transform=ax2.transAxes)
        
        # 3. IBD subtype distribution
        if not ibd_data.get('no_data'):
            subtype_counts = ibd_data['subtype_counts']
            colors = plt.cm.Set3(np.linspace(0, 1, len(subtype_counts)))
            wedges, texts, autotexts = ax3.pie(subtype_counts.values, labels=subtype_counts.index, 
                                              autopct='%1.1f%%', colors=colors, startangle=90)
            ax3.set_title('IBD Subtype Distribution', fontweight='bold')
        else:
            ax3.text(0.5, 0.5, 'No IBD Data Available', ha='center', va='center', transform=ax3.transAxes)
        
        # 4. Time between diagnoses for dual diagnosis patients
        dual_data = timing_data['dual_diagnosis_analysis']
        if not dual_data.get('no_data') and not dual_data.get('no_dual_patients'):
            time_intervals = dual_data['dual_diagnosis_data']['time_between_diagnoses_years'].abs()
            ax4.hist(time_intervals, bins=15, alpha=0.7, color='#d62728', edgecolor='black')
            ax4.axvline(time_intervals.mean(), color='red', linestyle='--', linewidth=2, 
                       label=f'Mean: {time_intervals.mean():.1f} years')
            ax4.set_xlabel('Years Between Diagnoses')
            ax4.set_ylabel('Number of Patients')
            ax4.set_title('Time Between IBD and CRC Diagnoses', fontweight='bold')
            ax4.legend()
        else:
            ax4.text(0.5, 0.5, 'No Dual Diagnosis Data', ha='center', va='center', transform=ax4.transAxes)
        
        plt.tight_layout()
        plt.show()
        return fig
    
    def create_cancer_characteristics_figure(self, figsize=(12, 8)):
        """
        Create cancer staging and location analysis figure
        """
        crc_data = self.results['disease_timing_analysis']['crc_analysis']
        
        if crc_data.get('no_data'):
            fig, ax = plt.subplots(figsize=figsize)
            ax.text(0.5, 0.5, 'No CRC Data Available', ha='center', va='center', transform=ax.transAxes)
            plt.show()
            return fig
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)
        
        # 1. Cancer stage distribution
        stage_counts = crc_data['stage_counts']
        colors = plt.cm.Set2(np.linspace(0, 1, len(stage_counts)))
        
        bars1 = ax1.bar(range(len(stage_counts)), stage_counts.values, color=colors)
        ax1.set_xlabel('Cancer Stage')
        ax1.set_ylabel('Number of Patients')
        ax1.set_title('CRC Stage Distribution', fontweight='bold')
        ax1.set_xticks(range(len(stage_counts)))
        ax1.set_xticklabels(stage_counts.index, rotation=45, ha='right')
        
        # Add value labels on bars
        for bar in bars1:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{int(height)}', ha='center', va='bottom')
        
        # 2. Cancer location distribution
        location_counts = crc_data['location_counts']
        colors2 = plt.cm.Set1(np.linspace(0, 1, len(location_counts)))
        
        wedges, texts, autotexts = ax2.pie(location_counts.values, labels=location_counts.index, 
                                          autopct='%1.1f%%', colors=colors2, startangle=90)
        ax2.set_title('CRC Anatomical Location', fontweight='bold')
        
        plt.tight_layout()
        plt.show()
        return fig
    
    def display_disease_timing_summary(self):
        """
        Display comprehensive disease timing and characteristics summary
        """
        timing_data = self.results['disease_timing_analysis']
        
        print("DISEASE TIMING AND CHARACTERISTICS ANALYSIS")
        print("="*60)
        
        # IBD Analysis Summary
        ibd_data = timing_data['ibd_analysis']
        if not ibd_data.get('no_data'):
            print("\nIBD ANALYSIS:")
            print("-" * 20)
            age_stats = ibd_data['age_statistics']
            print(f"Age at first IBD diagnosis:")
            print(f"  Mean: {age_stats['mean']:.1f} ± {age_stats['std']:.1f} years")
            print(f"  Median: {age_stats['50%']:.1f} years")
            print(f"  Range: {age_stats['min']:.1f} - {age_stats['max']:.1f} years")
            
            print(f"\nIBD Subtype Distribution:")
            for subtype, count in ibd_data['subtype_counts'].items():
                pct = ibd_data['subtype_distribution'][subtype]
                print(f"  {subtype}: {count} ({pct:.1f}%)")
        
        # CRC Analysis Summary
        crc_data = timing_data['crc_analysis']
        if not crc_data.get('no_data'):
            print("\nCRC ANALYSIS:")
            print("-" * 20)
            age_stats = crc_data['age_statistics']
            print(f"Age at first CRC diagnosis:")
            print(f"  Mean: {age_stats['mean']:.1f} ± {age_stats['std']:.1f} years")
            print(f"  Median: {age_stats['50%']:.1f} years")
            print(f"  Range: {age_stats['min']:.1f} - {age_stats['max']:.1f} years")
            
            print(f"\nCRC Stage Distribution:")
            for stage, count in crc_data['stage_counts'].items():
                pct = crc_data['stage_distribution'][stage]
                print(f"  {stage}: {count} ({pct:.1f}%)")
            
            print(f"\nCRC Location Distribution:")
            for location, count in crc_data['location_counts'].items():
                pct = crc_data['location_distribution'][location]
                print(f"  {location}: {count} ({pct:.1f}%)")
        
        # Dual Diagnosis Analysis
        dual_data = timing_data['dual_diagnosis_analysis']
        if not dual_data.get('no_data') and not dual_data.get('no_dual_patients'):
            print("\nDUAL DIAGNOSIS ANALYSIS:")
            print("-" * 30)
            time_stats = dual_data['time_interval_statistics']
            print(f"Time between IBD and CRC diagnoses:")
            print(f"  Mean interval: {time_stats['mean']:.1f} ± {time_stats['std']:.1f} years")
            print(f"  Median interval: {time_stats['50%']:.1f} years")
            print(f"  Range: {time_stats['min']:.1f} - {time_stats['max']:.1f} years")
            
            print(f"\nDiagnosis Order:")
            for order, count in dual_data['diagnosis_order_counts'].items():
                pct = dual_data['diagnosis_order_distribution'][order]
                print(f"  {order}: {count} ({pct:.1f}%)")
        
        print("\n" + "="*60)
    
    def create_age_distribution_figure(self, figsize=(12, 6)):
        """
        Create age distribution plots
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)
        
        df_plot = self.analyzer.person_df[self.analyzer.person_df['cohort'].isin(self.cohort_colors.keys())]
        
        # Age distribution histogram
        for cohort in self.cohort_colors.keys():
            cohort_ages = df_plot[df_plot['cohort'] == cohort]['age'].dropna()
            ax1.hist(cohort_ages, alpha=0.6, label=cohort, bins=20, 
                    color=self.cohort_colors[cohort], density=True)
        
        ax1.set_xlabel('Age (years)')
        ax1.set_ylabel('Density')
        ax1.set_title('Age Distribution by Cohort', fontweight='bold')
        ax1.legend()
        
        # Age group distribution
        age_group_data = self.results['demographic_summary']['age_groups']
        age_group_data.plot(kind='bar', stacked=True, ax=ax2, 
                           color=plt.cm.Set3(np.linspace(0, 1, len(age_group_data.columns))))
        ax2.set_xlabel('Cohort')
        ax2.set_ylabel('Percentage')
        ax2.set_title('Age Group Distribution by Cohort', fontweight='bold')
        ax2.legend(title='Age Group', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()
        return fig
    
    def create_demographic_distributions_figure(self, figsize=(14, 6)):
        """
        Create demographic distribution plots
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)
        
        # Gender distribution
        gender_data = self.results['demographic_summary']['gender']
        gender_data.plot(kind='bar', ax=ax1, color=list(self.cohort_colors.values()))
        ax1.set_xlabel('Cohort')
        ax1.set_ylabel('Percentage')
        ax1.set_title('Gender Distribution by Cohort', fontweight='bold')
        ax1.legend(title='Gender', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax1.tick_params(axis='x', rotation=45)
        
        # Race distribution (top 5 races)
        race_data = self.results['demographic_summary']['race']
        top_races = race_data.sum().sort_values(ascending=False).head(5).index
        race_data[top_races].plot(kind='bar', ax=ax2, 
                                 color=plt.cm.Set2(np.linspace(0, 1, len(top_races))))
        ax2.set_xlabel('Cohort')
        ax2.set_ylabel('Percentage')
        ax2.set_title('Race Distribution by Cohort (Top 5)', fontweight='bold')
        ax2.legend(title='Race', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()
        return fig
    
    def create_cohort_summary_figure(self, figsize=(12, 8), save_path=None):
        """
        Create publication-ready cohort summary figure - DEPRECATED
        Use individual figure methods instead
        """
        print("Note: Use individual figure methods for better notebook display")
        print("Available methods:")
        print("- visualizer.create_cohort_sizes_figure()")
        print("- visualizer.create_age_distribution_figure()")
        print("- visualizer.create_demographic_distributions_figure()")
        return None
    
    def create_demographic_comparison_table(self, save_path=None):
        """
        Create publication-ready demographic comparison table
        """
        # Get relevant cohorts
        relevant_cohorts = ['IBD Only', 'CRC Only', 'IBD + CRC']
        
        # Initialize table
        table_data = []
        
        # Sample sizes - fix key mapping
        cohort_summary = self.results['cohort_summary']
        cohort_key_mapping = {
            'IBD Only': 'IBD Only',
            'CRC Only': 'CRC Only', 
            'IBD + CRC': 'Both IBD & CRC'  # This is the actual key from generate_cohort_summary
        }
        
        for cohort in relevant_cohorts:
            actual_key = cohort_key_mapping[cohort]
            n = cohort_summary.loc[actual_key, 'Count']
            pct = cohort_summary.loc[actual_key + ' (%)', 'Count']
            table_data.append(['Sample size, n (%)', cohort, f"{n} ({pct}%)"])
        
        # Age statistics
        age_stats = self.results['demographic_summary']['age']
        for cohort in relevant_cohorts:
            if cohort in age_stats.index:
                mean_age = age_stats.loc[cohort, 'age_mean']
                std_age = age_stats.loc[cohort, 'age_std']
                table_data.append(['Age, mean ± SD', cohort, f"{mean_age:.1f} ± {std_age:.1f}"])
        
        # Gender distribution (assuming Female is a column)
        gender_stats = self.results['demographic_summary']['gender']
        if 'Female' in gender_stats.columns:
            for cohort in relevant_cohorts:
                if cohort in gender_stats.index:
                    female_pct = gender_stats.loc[cohort, 'Female']
                    table_data.append(['Female gender, %', cohort, f"{female_pct:.1f}"])
        
        # Convert to DataFrame
        table_df = pd.DataFrame(table_data, columns=['Characteristic', 'Cohort', 'Value'])
        
        # Pivot for better format
        summary_table = table_df.pivot(index='Characteristic', columns='Cohort', values='Value')
        
        if save_path:
            summary_table.to_csv(save_path)
            print(f"Table saved to {save_path}")
        
        return summary_table
    
    def create_statistical_comparison(self):
        """
        Perform statistical comparisons between cohorts
        """
        df = self.analyzer.person_df[self.analyzer.person_df['cohort'].isin(self.cohort_colors.keys())]
        
        stats_results = {}
        
        # Age comparison using ANOVA
        groups = [df[df['cohort'] == cohort]['age'].dropna() for cohort in self.cohort_colors.keys()]
        f_stat, p_value = stats.f_oneway(*groups)
        stats_results['age_anova'] = {'F-statistic': f_stat, 'p-value': p_value}
        
        # Chi-square test for gender distribution
        gender_crosstab = pd.crosstab(df['cohort'], df['gender'])
        chi2, chi2_p, dof, expected = stats.chi2_contingency(gender_crosstab)
        stats_results['gender_chi2'] = {'Chi-square': chi2, 'p-value': chi2_p, 'dof': dof}
        
        # Chi-square test for income distribution (if available)
        if 'household_income' in df.columns:
            income_df = df[df['household_income'].notna() & 
                          (df['household_income'] != 'Unknown')].copy()
            if len(income_df) > 20:  # Minimum sample size for chi-square
                try:
                    income_crosstab = pd.crosstab(income_df['cohort'], income_df['household_income'])
                    if income_crosstab.min().min() >= 1:  # Check for minimum expected frequencies
                        chi2, chi2_p, dof, expected = stats.chi2_contingency(income_crosstab)
                        stats_results['income_chi2'] = {'Chi-square': chi2, 'p-value': chi2_p, 'dof': dof}
                except:
                    stats_results['income_chi2'] = {'note': 'Insufficient data for chi-square test'}
        
        # Chi-square test for smoking status (if available)
        if 'smoking_status' in df.columns:
            smoking_df = df[df['smoking_status'].notna() & 
                           (df['smoking_status'] != 'Unknown')].copy()
            if len(smoking_df) > 20:  # Minimum sample size for chi-square
                try:
                    smoking_crosstab = pd.crosstab(smoking_df['cohort'], smoking_df['smoking_status'])
                    if smoking_crosstab.min().min() >= 1:  # Check for minimum expected frequencies
                        chi2, chi2_p, dof, expected = stats.chi2_contingency(smoking_crosstab)
                        stats_results['smoking_chi2'] = {'Chi-square': chi2, 'p-value': chi2_p, 'dof': dof}
                except:
                    stats_results['smoking_chi2'] = {'note': 'Insufficient data for chi-square test'}
        
        return stats_results
    
    def generate_all_publication_materials(self):
        """
        Generate all publication-ready materials (display only, no file saving)
        """
        print("Generating publication materials...")
        
        # Create demographic table
        demo_table = self.create_demographic_comparison_table()
        
        # Statistical comparisons
        stats_results = self.create_statistical_comparison()
        
        # Create disease timing summary table
        timing_table = self.create_disease_timing_table()
        
        print("Publication materials generated successfully!")
        
        return {
            'demographic_table': demo_table,
            'statistical_results': stats_results,
            'disease_timing_table': timing_table
        }
    
    def create_disease_timing_table(self):
        """
        Create publication-ready disease timing characteristics table
        """
        timing_data = self.results['disease_timing_analysis']
        
        table_data = []
        
        # IBD characteristics
        ibd_data = timing_data['ibd_analysis']
        if not ibd_data.get('no_data'):
            age_stats = ibd_data['age_statistics']
            table_data.extend([
                ['IBD Analysis', 'Sample Size', f"{int(age_stats['count'])}"],
                ['IBD Analysis', 'Age at diagnosis, mean ± SD', f"{age_stats['mean']:.1f} ± {age_stats['std']:.1f}"],
                ['IBD Analysis', 'Age at diagnosis, median (IQR)', f"{age_stats['50%']:.1f} ({age_stats['25%']:.1f}-{age_stats['75%']:.1f})"]
            ])
            
            # Add subtype distribution
            for subtype, count in ibd_data['subtype_counts'].items():
                pct = ibd_data['subtype_distribution'][subtype]
                table_data.append(['IBD Subtypes', subtype, f"{count} ({pct:.1f}%)"])
        
        # CRC characteristics
        crc_data = timing_data['crc_analysis']
        if not crc_data.get('no_data'):
            age_stats = crc_data['age_statistics']
            table_data.extend([
                ['CRC Analysis', 'Sample Size', f"{int(age_stats['count'])}"],
                ['CRC Analysis', 'Age at diagnosis, mean ± SD', f"{age_stats['mean']:.1f} ± {age_stats['std']:.1f}"],
                ['CRC Analysis', 'Age at diagnosis, median (IQR)', f"{age_stats['50%']:.1f} ({age_stats['25%']:.1f}-{age_stats['75%']:.1f})"]
            ])
            
            # Add stage distribution (top 3 only for readability)
            top_stages = crc_data['stage_counts'].head(3)
            for stage, count in top_stages.items():
                pct = crc_data['stage_distribution'][stage]
                table_data.append(['CRC Staging', stage, f"{count} ({pct:.1f}%)"])
        
        # Dual diagnosis characteristics
        dual_data = timing_data['dual_diagnosis_analysis']
        if not dual_data.get('no_data') and not dual_data.get('no_dual_patients'):
            time_stats = dual_data['time_interval_statistics']
            table_data.extend([
                ['Dual Diagnosis', 'Sample Size', f"{int(time_stats['count'])}"],
                ['Dual Diagnosis', 'Time between diagnoses, mean ± SD (years)', f"{time_stats['mean']:.1f} ± {time_stats['std']:.1f}"],
                ['Dual Diagnosis', 'Time between diagnoses, median (years)', f"{time_stats['50%']:.1f}"]
            ])
            
            # Add diagnosis order
            for order, count in dual_data['diagnosis_order_counts'].items():
                pct = dual_data['diagnosis_order_distribution'][order]
                table_data.append(['Diagnosis Order', order, f"{count} ({pct:.1f}%)"])
        
        # Convert to DataFrame
        if table_data:
            timing_table = pd.DataFrame(table_data, columns=['Category', 'Characteristic', 'Value'])
        else:
            timing_table = pd.DataFrame(columns=['Category', 'Characteristic', 'Value'])
        
        return timing_table
    
    def display_all_figures(self):
        """
        Display all figures in separate cells for better notebook presentation
        """
        print("Displaying Figure 1: Cohort Sizes")
        print("="*40)
        self.create_cohort_sizes_figure()
        
        print("\nDisplaying Figure 2: Age Distributions")
        print("="*40)
        self.create_age_distribution_figure()
        
        print("\nDisplaying Figure 3: Demographic Distributions")
        print("="*40)
        self.create_demographic_distributions_figure()
        
        print("\nDisplaying Figure 4: Survey Characteristics (Income & Smoking)")
        print("="*40)
        self.create_survey_characteristics_figure()
        
        print("\nDisplaying Figure 5: Disease Timing Analysis")
        print("="*40)
        self.create_disease_timing_figure()
        
        print("\nDisplaying Figure 6: Cancer Characteristics")
        print("="*40)
        self.create_cancer_characteristics_figure()
        
        print("\nDisease Timing Summary:")
        print("="*40)
        self.display_disease_timing_summary()

def display_results(results):
    """
    Display analysis results in a formatted manner
    """
    print("\n" + "="*60)
    print("ALL OF US COHORT ANALYSIS RESULTS")
    print("="*60)
    
    # Cohort Summary
    print("\nCOHORT SUMMARY")
    print("-"*30)
    print(results['cohort_summary'])
    
    # Demographic Summary - Age
    print("\nDEMOGRAPHIC SUMMARY - AGE STATISTICS")
    print("-"*50)
    print(results['demographic_summary']['age'])
    
    # Demographic Summary - Gender
    print("\nGENDER DISTRIBUTION (% by cohort)")
    print("-"*40)
    print(results['demographic_summary']['gender'])
    
    # Demographic Summary - Race
    print("\nRACE DISTRIBUTION (% by cohort)")
    print("-"*40)
    # Age group distribution (top 5 races)
    race_df = results['demographic_summary']['race']
    top_races = race_df.sum().sort_values(ascending=False).head(5).index
    print(race_df[top_races])
    
    # Income distribution (if available)
    if 'income' in results['demographic_summary']:
        print("\nINCOME DISTRIBUTION (% by cohort)")
        print("-"*40)
        income_df = results['demographic_summary']['income']
        print(income_df)
    
    # Smoking status distribution (if available)
    if 'smoking' in results['demographic_summary']:
        print("\nSMOKING STATUS DISTRIBUTION (% by cohort)")
        print("-"*40)
        smoking_df = results['demographic_summary']['smoking']
        print(smoking_df)
    
    # Condition Summary
    condition_stats, top_conditions = results['condition_summary']
    print("\nCONDITION STATISTICS")
    print("-"*30)
    print(condition_stats)
    
    # Top conditions
    print("\nTOP CONDITIONS BY COHORT")
    print("-"*35)
    for cohort, conditions in top_conditions.items():
        print(f"\n{cohort}:")
        for i, (condition, count) in enumerate(conditions.items(), 1):
            print(f"  {i}. {condition}: {count}")
    
    # Disease timing analysis summary
    if 'disease_timing_analysis' in results:
        timing_data = results['disease_timing_analysis']
        
        print("\nDISEASE TIMING SUMMARY")
        print("-"*30)
        
        # IBD timing summary
        ibd_data = timing_data['ibd_analysis']
        if not ibd_data.get('no_data'):
            age_stats = ibd_data['age_statistics']
            print(f"IBD first diagnosis age: {age_stats['mean']:.1f} ± {age_stats['std']:.1f} years")
            print(f"IBD subtypes: {len(ibd_data['subtype_counts'])} types identified")
        
        # CRC timing summary
        crc_data = timing_data['crc_analysis'] 
        if not crc_data.get('no_data'):
            age_stats = crc_data['age_statistics']
            print(f"CRC first diagnosis age: {age_stats['mean']:.1f} ± {age_stats['std']:.1f} years")
            print(f"CRC stages identified: {len(crc_data['stage_counts'])} categories")
        
        # Dual diagnosis summary
        dual_data = timing_data['dual_diagnosis_analysis']
        if not dual_data.get('no_data') and not dual_data.get('no_dual_patients'):
            time_stats = dual_data['time_interval_statistics']
            print(f"Time between diagnoses: {time_stats['mean']:.1f} ± {time_stats['std']:.1f} years")

# Main execution
def main(survey_df=None):
    """
    Main analysis execution function
    """
    # Initialize analyzer with your dataframes (including optional survey data)
    analyzer = CohortAnalyzer(dataset_51076585_person_df, dataset_51076585_condition_df, survey_df)
    
    # Run complete analysis
    results = analyzer.run_full_analysis()
    
    # Display results
    display_results(results)
    
    # Create publication visualizer
    visualizer = PublicationVisualizer(analyzer, results)
    
    # Generate publication materials
    pub_materials = visualizer.generate_all_publication_materials()
    
    # Return analyzer, results, and publication materials
    return analyzer, results, visualizer, pub_materials

# Additional utility functions for genomics pipeline
def export_cohort_lists(analyzer, output_dir="./cohorts/"):
    """
    Export person IDs for each cohort (useful for genomics analysis)
    """
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    for cohort_name, person_ids in analyzer.cohorts.items():
        if person_ids:  # Only export non-empty cohorts
            filepath = os.path.join(output_dir, f"{cohort_name}_person_ids.txt")
            with open(filepath, 'w') as f:
                for person_id in sorted(person_ids):
                    f.write(f"{person_id}\n")
            print(f"Exported {len(person_ids)} IDs to {filepath}")

# Execute analysis
if __name__ == "__main__":
    # Pass survey data to main function (use your survey dataframe variable name)
    analyzer, analysis_results, visualizer, pub_materials = main(survey_df=dataset_51076585_survey_df)
    
    # Display publication-ready summary table
    print("\nPUBLICATION-READY DEMOGRAPHIC TABLE")
    print("-"*50)
    demo_table = pub_materials['demographic_table']
    print(demo_table)
    
    # Display disease timing characteristics table
    print("\nDISEASE TIMING CHARACTERISTICS TABLE")
    print("-"*50)
    timing_table = pub_materials['disease_timing_table']
    print(timing_table)
    
    # Display statistical results
    print("\nSTATISTICAL COMPARISONS")
    print("-"*30)
    stats = pub_materials['statistical_results']
    print(f"Age comparison (ANOVA): F={stats['age_anova']['F-statistic']:.3f}, p={stats['age_anova']['p-value']:.3e}")
    print(f"Gender distribution (Chi-square): χ²={stats['gender_chi2']['Chi-square']:.3f}, p={stats['gender_chi2']['p-value']:.3e}")
    
    # Display survey-based statistical comparisons if available
    if 'income_chi2' in stats:
        if 'note' in stats['income_chi2']:
            print(f"Income distribution: {stats['income_chi2']['note']}")
        else:
            print(f"Income distribution (Chi-square): χ²={stats['income_chi2']['Chi-square']:.3f}, p={stats['income_chi2']['p-value']:.3e}")
    
    if 'smoking_chi2' in stats:
        if 'note' in stats['smoking_chi2']:
            print(f"Smoking status: {stats['smoking_chi2']['note']}")
        else:
            print(f"Smoking status (Chi-square): χ²={stats['smoking_chi2']['Chi-square']:.3f}, p={stats['smoking_chi2']['p-value']:.3e}")
    
    # Export cohort lists for genomics pipeline
    #export_cohort_lists(analyzer)
    
    # Access cleaned data with cohort labels for further analysis
    final_dataset = analyzer.person_df
    cohort_assignments = analyzer.cohorts
    
    print(f"\nFinal dataset shape: {final_dataset.shape}")
    print(f"Cohorts identified: {list(cohort_assignments.keys())}")
    print(f"Ready for genomics analysis of shared splicing mutations!")
    
    # Check if survey data was successfully processed
    if 'household_income' in final_dataset.columns:
        income_coverage = (final_dataset['household_income'].notna() & 
                          (final_dataset['household_income'] != 'Unknown')).mean() * 100
        print(f"Survey data coverage - Income: {income_coverage:.1f}% of patients")
    
    if 'smoking_status' in final_dataset.columns:
        smoking_coverage = (final_dataset['smoking_status'].notna() & 
                           (final_dataset['smoking_status'] != 'Unknown')).mean() * 100
        print(f"Survey data coverage - Smoking: {smoking_coverage:.1f}% of patients")
    
    # Display all publication figures
    print("\n" + "="*60)
    print("PUBLICATION-READY FIGURES")
    print("="*60)
    visualizer.display_all_figures()