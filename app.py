import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


st.set_page_config(
    page_title="Dashboard de Salários na Área de Dados",
    page_icon="📊",
    layout="wide",
)

df = pd.read_csv("https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv")

st.sidebar.header("🔍 Filtros")

anos_disponiveis = sorted(df['ano'].unique())
anos_selecionados = st.sidebar.multiselect("Ano", anos_disponiveis, default=anos_disponiveis)

senioridades_disponiveis = sorted(df['senioridade'].unique())
senioridades_selecionadas = st.sidebar.multiselect("Senioridade", senioridades_disponiveis, default=senioridades_disponiveis)

contratos_disponiveis = sorted(df['contrato'].unique())
contratos_selecionados = st.sidebar.multiselect("Tipo de Contrato", contratos_disponiveis, default=contratos_disponiveis)

tamanhos_disponiveis = sorted(df['tamanho_empresa'].unique())
tamanhos_selecionados = st.sidebar.multiselect("Tamanho da Empresa", tamanhos_disponiveis, default=tamanhos_disponiveis)

df_filtrado = df[
    (df['ano'].isin(anos_selecionados)) &
    (df['senioridade'].isin(senioridades_selecionadas)) &
    (df['contrato'].isin(contratos_selecionados)) &
    (df['tamanho_empresa'].isin(tamanhos_selecionados))
]

st.title("🎲 Dashboard de Análise de Salários na Área de Dados")
st.markdown("Explore os dados salariais na área de dados nos últimos anos. Utilize os filtros à esquerda para refinar sua análise.")

st.subheader("Métricas gerais (Salário anual em USD)")

if not df_filtrado.empty:
    salario_medio = df_filtrado['usd'].mean()
    salario_maximo = df_filtrado['usd'].max()
    total_registros = df_filtrado.shape[0]
    cargo_mais_frequente = df_filtrado["cargo"].mode()[0]
else:
    salario_medio, salario_mediano, salario_maximo, total_registros, cargo_mais_comum = 0, 0, 0, ""

col1, col2, col3, col4 = st.columns(4)
col1.metric("Salário médio", f"${salario_medio:,.0f}")
col2.metric("Salário máximo", f"${salario_maximo:,.0f}")
col3.metric("Total de registros", f"{total_registros:,}")
col4.metric("Cargo mais frequente", cargo_mais_frequente)

st.markdown("---")

st.subheader("Gráficos")

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    if not df_filtrado.empty:
        top_cargos = df_filtrado.groupby('cargo')['usd'].mean().nlargest(10).sort_values(ascending=True).reset_index()
        grafico_cargos = px.bar(
            top_cargos,
            x='usd',
            y='cargo',
            orientation='h',
            title="Top 10 cargos por salário médio",
            labels={'usd': 'Média salarial anual (USD)', 'cargo': ''}
        )
        grafico_cargos.update_layout(title_x=0.1, yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(grafico_cargos, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de cargos.")

with col_graf2:
    if not df_filtrado.empty:
        grafico_hist = px.histogram(
            df_filtrado,
            x='usd',
            nbins=30,
            title="Distribuição de salários anuais",
            labels={'usd': 'Faixa salarial (USD)', 'count': ''}
        )
        grafico_hist.update_layout(title_x=0.1)
        st.plotly_chart(grafico_hist, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de distribuição.")

col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    if not df_filtrado.empty:
        remoto_contagem = df_filtrado['remoto'].value_counts().reset_index()
        remoto_contagem.columns = ['tipo_trabalho', 'quantidade']
        grafico_remoto = px.pie(
            remoto_contagem,
            names='tipo_trabalho',
            values='quantidade',
            title='Proporção dos tipos de trabalho',
            hole=0.5  
        )
        grafico_remoto.update_traces(textinfo='percent+label')
        grafico_remoto.update_layout(title_x=0.1)
        st.plotly_chart(grafico_remoto, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico dos tipos de trabalho.")

with col_graf4:
    if not df_filtrado.empty:
        df_ds = df_filtrado[df_filtrado['cargo'] == 'Data Scientist']
        media_ds_pais = df_ds.groupby('residencia_iso3')['usd'].mean().reset_index()
        grafico_paises = px.choropleth(media_ds_pais,
            locations='residencia_iso3',
            color='usd',
            color_continuous_scale='rdylgn',
            title='Salário médio de Cientista de Dados por país',
            labels={'usd': 'Salário médio (USD)', 'residencia_iso3': 'País'})
        grafico_paises.update_layout(title_x=0.1)
        st.plotly_chart(grafico_paises, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de países.")

#Teste Globo interativo

st.subheader("Globo interativo — Salário médio por país")

col_globo1, col_globo2 = st.columns([2, 1])

with col_globo2:
    if not df_filtrado.empty:
        cargos_para_globo = sorted(df_filtrado['cargo'].unique())
        cargo_globo = st.selectbox("Cargo para o globo", cargos_para_globo, index=0)
        min_registros = st.slider("Mínimo de registros por país", 1, 20, 3, 1)
        velocidade_ms = st.slider("Velocidade de rotação (ms por frame)", 10, 200, 50, 10)
        rotacao_automatica = st.toggle("Ativar rotação automática", value=True)
    else:
        cargo_globo = None
        min_registros = 3
        velocidade_ms = 50
        rotacao_automatica = False

with col_globo1:
    if cargo_globo is not None and 'residencia_iso3' in df_filtrado.columns:
        df_cargo = df_filtrado[df_filtrado['cargo'] == cargo_globo].copy()

        agg = (
            df_cargo.groupby('residencia_iso3', as_index=False)
            .agg(salario_medio_usd=('usd', 'mean'), n=('usd', 'size'))
        )
        agg = agg[agg['n'] >= min_registros].dropna(subset=['residencia_iso3'])
        if agg.empty:
            st.info("Após aplicar o mínimo de registros, não há países suficientes para plotar.")
        else:
            fig = px.choropleth(
                agg,
                locations='residencia_iso3',
                color='salario_medio_usd',
                color_continuous_scale='Viridis',
                labels={'salario_medio_usd': 'Salário médio (USD)'},
                title=f"Salário médio por país — {cargo_globo}"
            )

            fig.update_geos(
                projection_type="orthographic",
                showocean=True, oceancolor="rgba(230,240,255,1)",
                showland=True, landcolor="rgba(240,240,240,1)",
                showcountries=True, countrycolor="rgba(120,120,120,0.5)",
                showframe=False, showcoastlines=True, coastlinecolor="rgba(100,100,100,0.4)"
            )
            fig.update_layout(
                title=dict(x=0.02, y=0.98, xanchor="left", yanchor="top", font=dict(size=18)),
                margin=dict(l=0, r=0, t=60, b=0),
                coloraxis_colorbar=dict(title="USD", ticks="outside", tickprefix="US$ "),
                paper_bgcolor="white",
                plot_bgcolor="white",
                hoverlabel=dict(bgcolor="white", font_size=12, namelength=-1),
            )

            menus = []

            if rotacao_automatica:
                frames = []
                for lon in range(-180, 181, 2):
                    frames.append(go.Frame(layout={"geo": {"projection": {"rotation": {"lon": lon, "lat": 15}}}}))
                fig.frames = frames

                menus.append({
                    "type": "buttons",
                    "showactive": False,
                    "buttons": [
                        {
                            "label": "Girar",
                            "method": "animate",
                            "args": [None, {"frame": {"duration": velocidade_ms, "redraw": True},
                                            "fromcurrent": True, "loop": True}]
                        },
                        {
                            "label": "Parar",
                            "method": "animate",
                            "args": [[None], {"mode": "immediate",
                                              "frame": {"duration": 0, "redraw": False},
                                              "transition": {"duration": 0}}]
                        }
                    ],
                    "x": 0.02, "y": 0.01, "xanchor": "left", "yanchor": "bottom"
                })

            rotacoes = [{"lon": lon, "lat": 15} for lon in [-100, -50, 0, 50, 100, 150, 180]]
            botoes_vistas = []
            for i, rot in enumerate(rotacoes, start=1):
                botoes_vistas.append(dict(
                    label=f"Vista {i}",
                    method="relayout",
                    args=[{"geo.projection.rotation": rot}]
                ))
            menus.append(dict(
                type="buttons",
                direction="right",
                x=0.02, y=0.08,
                xanchor="left", yanchor="bottom",
                showactive=True,
                buttons=botoes_vistas
            ))

            fig.update_layout(updatemenus=menus)

            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Não foi possível montar o globo: verifique se há dados filtrados e a coluna 'residencia_iso3'.")

st.subheader("Dados Detalhados")
st.dataframe(df_filtrado)