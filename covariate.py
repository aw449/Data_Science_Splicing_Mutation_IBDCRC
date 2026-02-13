import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

def calculate_covariate_effect_sizes(burden_results, covariates, variant_data):
    """
    Calculate effect sizes of each covariate on genetic associations
    """
    print("Calculating covariate effect sizes...")
    
    # Get a representative gene with good sample size for analysis
    gene_counts = variant_data['target_gene'].value_counts()
    test_gene = gene_counts.index[0]  # Most variant-rich gene
    
    print(f"Using {test_gene} as representative gene (n_variants = {gene_counts.iloc[0]})")
    
    # Get data for this gene
    gene_data = variant_data[variant_data['target_gene'] == test_gene].copy()
    
    # Calculate burden per person
    person_burdens = gene_data.groupby('person_id').agg({
        'vid': 'count',
        'phenotype': 'first'
    }).reset_index()
    
    # Merge with covariates
    analysis_data = covariates.merge(person_burdens, on='person_id', how='left')
    analysis_data['vid'] = analysis_data['vid'].fillna(0)  # No variants = 0 burden
    analysis_data['phenotype'] = analysis_data['phenotype'].fillna(0)
    
    # Prepare data
    covar_cols = ['age', 'sex', 'ever_smoker', 'income_ordinal', 'pc1', 'pc2', 'pc3', 'pc4', 'pc5']
    X = analysis_data[covar_cols].values.astype(float)
    y = analysis_data['phenotype'].values.astype(int)
    burden = analysis_data['vid'].values
    
    # Standardize continuous variables
    scaler = StandardScaler()
    continuous_indices = [0, 3, 4, 5, 6, 7, 8]  # age, income, pc1-5
    X_scaled = X.copy()
    X_scaled[:, continuous_indices] = scaler.fit_transform(X[:, continuous_indices])
    
    effect_sizes = []
    
    # Test each covariate's effect on the association
    for i, covar in enumerate(covar_cols):
        try:
            # Model 1: Burden + all other covariates (excluding current one)
            other_indices = [j for j in range(len(covar_cols)) if j != i]
            X_without_covar = np.column_stack([burden.reshape(-1, 1), X_scaled[:, other_indices]])
            
            # Model 2: Burden + all covariates (including current one)  
            X_with_covar = np.column_stack([burden.reshape(-1, 1), X_scaled])
            
            # Fit models
            model_without = LogisticRegression(penalty=None, max_iter=1000).fit(X_without_covar, y)
            model_with = LogisticRegression(penalty=None, max_iter=1000).fit(X_with_covar, y)
            
            # Calculate log-likelihood difference
            ll_without = np.sum(y * np.log(model_without.predict_proba(X_without_covar)[:, 1] + 1e-15) + 
                               (1 - y) * np.log(model_without.predict_proba(X_without_covar)[:, 0] + 1e-15))
            ll_with = np.sum(y * np.log(model_with.predict_proba(X_with_covar)[:, 1] + 1e-15) + 
                            (1 - y) * np.log(model_with.predict_proba(X_with_covar)[:, 0] + 1e-15))
            
            # Effect size metrics
            lr_diff = 2 * (ll_with - ll_without)
            
            # Coefficient of the covariate in the full model
            covar_coef = model_with.coef_[0][i + 1]  # +1 because burden is first
            covar_or = np.exp(covar_coef)
            
            # Pseudo R-squared change
            null_accuracy = max(y.mean(), 1 - y.mean())  # Baseline accuracy
            accuracy_without = model_without.score(X_without_covar, y)
            accuracy_with = model_with.score(X_with_covar, y)
            accuracy_change = accuracy_with - accuracy_without
            
            # Cohen's f-squared (effect size for regression)
            r2_without = 1 - (ll_without / np.sum(y * np.log(y.mean() + 1e-15) + (1-y) * np.log(1-y.mean() + 1e-15)))
            r2_with = 1 - (ll_with / np.sum(y * np.log(y.mean() + 1e-15) + (1-y) * np.log(1-y.mean() + 1e-15)))
            
            cohens_f2 = (r2_with - r2_without) / (1 - r2_with) if (1 - r2_with) > 0 else 0
            
            effect_sizes.append({
                'covariate': covar,
                'coefficient': covar_coef,
                'odds_ratio': covar_or,
                'lr_statistic': lr_diff,
                'accuracy_change': accuracy_change * 100,  # Convert to percentage
                'cohens_f2': cohens_f2,
                'r2_change': r2_with - r2_without
            })
            
        except Exception as e:
            print(f"Error processing {covar}: {e}")
            continue
    
    return pd.DataFrame(effect_sizes)

def plot_covariate_effects(effect_df):
    """
    Simple visualization of covariate effect sizes
    """
    if len(effect_df) == 0:
        print("No effect size data to plot")
        return None
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
    
    # Clean up covariate names for display
    display_names = {
        'age': 'Age',
        'sex': 'Sex (Female)',
        'ever_smoker': 'Ever Smoker',
        'income_ordinal': 'Income Level',
        'pc1': 'PC1',
        'pc2': 'PC2',
        'pc3': 'PC3',
        'pc4': 'PC4',
        'pc5': 'PC5'
    }
    
    effect_df['display_name'] = effect_df['covariate'].map(display_names)
    
    # 1. Odds ratios for each covariate
    colors = ['red' if abs(np.log(or_val)) > np.log(1.1) else 'blue' for or_val in effect_df['odds_ratio']]
    bars1 = ax1.barh(range(len(effect_df)), effect_df['odds_ratio'], color=colors, alpha=0.7)
    ax1.set_yticks(range(len(effect_df)))
    ax1.set_yticklabels(effect_df['display_name'])
    ax1.set_xlabel('Odds Ratio')
    ax1.set_title('Covariate Effects on Disease Risk\n(Red = OR > 1.1 or < 0.91)')
    ax1.axvline(x=1, color='gray', linestyle='--', alpha=0.7)
    ax1.set_xscale('log')
    
    # Add OR values as text
    for i, (bar, or_val) in enumerate(zip(bars1, effect_df['odds_ratio'])):
        ax1.text(or_val + 0.02 if or_val > 1 else or_val - 0.02, bar.get_y() + bar.get_height()/2,
                f'{or_val:.2f}', ha='left' if or_val > 1 else 'right', va='center', fontsize=9)
    
    # 2. Model accuracy improvement
    bars2 = ax2.barh(range(len(effect_df)), effect_df['accuracy_change'], 
                     color=['green' if x > 0 else 'orange' for x in effect_df['accuracy_change']], alpha=0.7)
    ax2.set_yticks(range(len(effect_df)))
    ax2.set_yticklabels(effect_df['display_name'])
    ax2.set_xlabel('Accuracy Change (%)')
    ax2.set_title('Model Accuracy Improvement\nWhen Including Each Covariate')
    ax2.axvline(x=0, color='gray', linestyle='--', alpha=0.7)
    
    # 3. Cohen's f-squared (effect size)
    bars3 = ax3.barh(range(len(effect_df)), effect_df['cohens_f2'], color='purple', alpha=0.7)
    ax3.set_yticks(range(len(effect_df)))
    ax3.set_yticklabels(effect_df['display_name'])
    ax3.set_xlabel("Cohen's f²")
    ax3.set_title("Effect Sizes (Cohen's f²)\nSmall: 0.02, Medium: 0.15, Large: 0.35")
    ax3.axvline(x=0.02, color='orange', linestyle=':', alpha=0.7, label='Small')
    ax3.axvline(x=0.15, color='red', linestyle=':', alpha=0.7, label='Medium')
    ax3.axvline(x=0.35, color='darkred', linestyle=':', alpha=0.7, label='Large')
    ax3.legend()
    
    # 4. R-squared change
    bars4 = ax4.barh(range(len(effect_df)), effect_df['r2_change'] * 100, color='teal', alpha=0.7)
    ax4.set_yticks(range(len(effect_df)))
    ax4.set_yticklabels(effect_df['display_name'])
    ax4.set_xlabel('R² Change (%)')
    ax4.set_title('Variance Explained by Each Covariate')
    ax4.axvline(x=0, color='gray', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    plt.show()
    
    # Print summary
    print("\nCOVARIATE EFFECT SUMMARY")
    print("="*40)
    print("Strongest effects (by Cohen's f²):")
    top_effects = effect_df.nlargest(3, 'cohens_f2')
    for _, row in top_effects.iterrows():
        print(f"  {row['display_name']}: f² = {row['cohens_f2']:.3f}, OR = {row['odds_ratio']:.2f}")
    
    print(f"\nMost influential covariates (accuracy improvement > 0.1%):")
    influential = effect_df[effect_df['accuracy_change'] > 0.1]
    for _, row in influential.iterrows():
        print(f"  {row['display_name']}: +{row['accuracy_change']:.2f}% accuracy")
    
    return fig

# Run the analysis
if 'global_burden_results' in globals() and 'global_covariates' in globals() and 'global_variant_data' in globals():
    print("Calculating effect sizes for covariates on genetic associations...")
    
    # Calculate effect sizes
    covariate_effects = calculate_covariate_effect_sizes(
        global_burden_results, 
        global_covariates, 
        global_variant_data
    )
    
    # Plot results
    if len(covariate_effects) > 0:
        effect_fig = plot_covariate_effects(covariate_effects)
        
        # Display the full table
        print("\nFULL COVARIATE EFFECT TABLE:")
        print("="*50)
        with pd.option_context('display.max_columns', None, 'display.width', None):
            print(covariate_effects.round(4).to_string(index=False))
    else:
        print("No covariate effects calculated")
        
else:
    print("Required global variables not found:")
    for var in ['global_burden_results', 'global_covariates', 'global_variant_data']:
        print(f"  {var}: {'✓' if var in globals() else '✗'}")