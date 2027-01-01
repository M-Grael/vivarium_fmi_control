import matplotlib.pyplot as plt

def _filter_requirement(df):
    df['fmi_requirement'] = df['fmi_requirement'].astype('int64')
    df = df[df['fmi_requirement'] == 6].copy()
    return df

def irts_during_training(df):
    df = _filter_requirement(df)
    df = df[df['array'] == 'IRT_Array']
    df = df.sort_values(by=['sid', 'indice']).reset_index(drop=True)
    df = df[['sid', 'subject', 'session', 'valor_s']]
    df['irt_idx'] = df.groupby('subject').cumcount() + 1

    fig, ax = plt.subplots(1, 1, figsize=(5, 5))
    ax.scatter(df['irt_idx'], df['valor_s'])
    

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
    print('abacate')