from config import *
from src.utils.data_handling import _filter_requirement, _descriptive_measures_arrays

def training_stability(array_df):
    df = array_df.copy()
    df = _filter_requirement(df)
    training_df = df[['sid', 'subject', 'session', 'trials', 
                        'correct_trials', 'lever_presses', 'array', 
                        'indice', 'valor_s', 'tempo_s']].copy()
    
    training_df = _descriptive_measures_arrays(training_df).reset_index(drop=True)
    print(training_df.head())
    

def irts_during_training(df):
    df = _filter_requirement(df)
    df = df[df['array'] == 'IRT_Array']
    df = df.sort_values(by=['sid', 'indice']).reset_index(drop=True)
    df = df[['sid', 'subject', 'session', 'valor_s']]
    df['irt_idx'] = df.groupby('subject').cumcount() + 1

    fig, ax = plt.subplots(1, 1, figsize=(5, 5))
    ax.scatter(df['irt_idx'], df['valor_s'], color="#FFFFFF00", edgecolors='black', alpha=0.3)

    ax.set_ylim(0, 18)
    ax.set_xlim(left=0)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    ax.set_ylabel('IRT duration')
    ax.set_xlabel('IRT index')
    
    fig.tight_layout()
    for OUTPUT_PATH in OUTPUTS_PATHS:
        OUTPUT_PATH = OUTPUT_PATH / 'training_secondary_analysis'
        OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
        plt.savefig(OUTPUT_PATH / 'ordered_training_irts.jpeg', dpi=400)
    plt.close(fig)

def temporal_regulation_draft(irts, T):
    import pymc as pm
    import arviz as az

    with pm.Model() as model:
        # Priors interpretáveis (média centrada em T e desvio padrão positivo)
        mu = pm.TruncatedNormal("mu", mu=T, sigma=T * 0.5, lower=0.0)
        sigma = pm.HalfNormal("sigma", sigma=3.0)
        
        # Verossimilhança (Gamma é sempre > 0, ideal para IRTs)
        x_ms = pm.Gamma("x_ms", mu=mu, sigma=sigma, observed=irts)
        
        # Amostragem
        idata = pm.sample(draws=1000, tune=1000, chains=2, random_seed=42)

    # 1. Imprime o sumário no terminal
    summary = az.summary(idata, var_names=["mu", "sigma"])
    print("\n--- Sumário da Posterior ---")
    print(summary)

    # 2. Plota e exibe a janela do gráfico
    az.plot_posterior(idata, var_names=["mu", "sigma"], ref_val={"mu": [{"ref_val": T}]})
    plt.tight_layout()
    plt.show()

    return model, idata

if __name__ == '__main__':
    from src.io.leitura_abet import ler_abet_folder
    dfs = ler_abet_folder(INPUT_FOLDER)
    df = dfs['arrays']
    training_stability(df)
