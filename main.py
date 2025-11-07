import time
import streamlit as st

# Configuração da página
st.set_page_config(
    page_title="CloudForge",
    page_icon="☁️",
    layout="wide"
)

st.title("☁️ CloudForge")
st.caption("Platform Engineering: Provisionando recursos com Terraform CDKTF + Python")

st.divider()

# === 1. Catálogo de Golden Paths ===
st.sidebar.header("📦 Catálogo de Golden Paths")
catalogo = {
    "Lambda Function": "Executa código Python ou Node.js em ambiente serverless.",
    "S3 Bucket": "Armazena arquivos com controle de versão e políticas.",
    "Container App (Docker)": "Executa aplicações containerizadas localmente.",
}

opcao = st.sidebar.radio("Escolha um recurso para provisionar:", list(catalogo.keys()))
st.subheader(f"🧩 {opcao}")
st.write(catalogo[opcao])
st.divider()

# === 2. Formulário dinâmico de parâmetros ===
with st.form("form_params"):
    st.subheader("⚙️ Parâmetros de Provisionamento")
    nome = st.text_input("Nome do recurso", f"{opcao.replace(' ', '-').lower()}-demo")

    if opcao == "Lambda Function":
        runtime = st.selectbox("Runtime", ["python3.11", "nodejs18.x"])
        dependencias = st.text_area("Dependências (requirements.txt)", "requests\npandas")
    elif opcao == "S3 Bucket":
        versioning = st.checkbox("Ativar versionamento", value=True)
        public_access = st.selectbox("Acesso público", ["Privado", "Leitura pública"])
    elif opcao == "Container App (Docker)":
        imagem = st.text_input("Imagem Docker", "python:3.11-slim")
        porta = st.number_input("Porta de exposição", 8000, 65535, 8080)

    submit = st.form_submit_button("🚀 Provisionar recurso")

# === 3. Execução e streaming de logs ===
if submit:
    st.divider()
    st.subheader("📜 Logs de execução")

    log_box = st.empty()
    progress = st.progress(0)

    fake_logs = [
        "Inicializando contexto do Terraform CDK...",
        f"Construindo stack para {opcao}...",
        "Gerando arquivos de configuração...",
        "Executando terraform synth...",
        "Aplicando alterações (terraform apply)...",
        f"Recurso {nome} provisionado com sucesso!",
    ]

    for i, msg in enumerate(fake_logs):
        progress.progress((i + 1) / len(fake_logs))
        log_box.code(msg)
        time.sleep(1.5)

    st.success(f"✅ {opcao} '{nome}' criado com sucesso!")

    # Output simulado
    with st.expander("📄 Output da Stack"):
        st.json({
            "resource_name": nome,
            "type": opcao,
            "status": "active",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        })
