import streamlit as st
import tempfile
import subprocess
import os
import sys
from cdktf import App
from stacks import STACK_CLASSES


# ========================
# Função principal de deploy
# ========================
def deploy_stack(name, provider, image, internal_port, external_port, application):
    st.session_state.logs = ""

    def log(msg):
        st.session_state.logs += msg + "\n"
        placeholder.code(st.session_state.logs, language="bash")

    try:
        log(f"🚀 Iniciando deploy da stack '{application}' com provider '{provider}'...")

        if not name.strip():
            log("❌ Erro: nome do projeto não pode estar vazio.")
            return

        if application not in STACK_CLASSES:
            log(f"❌ Tipo de aplicação '{application}' não suportado.")
            return

        with tempfile.TemporaryDirectory() as temp_dir:
            app = App(outdir=temp_dir)
            stack_class = STACK_CLASSES[application]
            stack = stack_class(
                app,
                f"{name}_{application}_stack",
                name=name,
                provider=provider,
                nginx_image=image,
                internal_port=internal_port,
                external_port=external_port
            )
            app.synth()

            terraform_dir = os.path.join(temp_dir, "stacks", f"{name}_{application}_stack")

            if not os.path.exists(terraform_dir):
                log(f"❌ Diretório Terraform não encontrado: {terraform_dir}")
                return

            # Terraform init
            log("📦 Executando `terraform init`...")
            init_proc = subprocess.run(
                ["terraform", "init", "-no-color"],
                cwd=terraform_dir,
                capture_output=True,
                text=True
            )
            log(init_proc.stdout)
            if init_proc.returncode != 0:
                log(f"❌ Erro no terraform init:\n{init_proc.stderr}")
                return

            # Terraform apply
            log("⚙️ Executando `terraform apply`...")
            apply_proc = subprocess.run(
                ["terraform", "apply", "-auto-approve", "-no-color"],
                cwd=terraform_dir,
                capture_output=True,
                text=True
            )
            log(apply_proc.stdout)
            if apply_proc.returncode != 0:
                log(f"❌ Erro no terraform apply:\n{apply_proc.stderr}")
                return

            log("✅ Deploy concluído com sucesso!")

    except Exception as e:
        log(f"❌ Erro inesperado durante o deploy: {e}")


# ========================
# Interface Streamlit
# ========================
def main():
    st.set_page_config(
        page_title="CloudForge - Terraform CDKTF",
        page_icon="☁️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.markdown("""
    <style>
    .block-container {padding-top: 2rem; padding-bottom: 2rem;}
    .stButton>button {width: 100%; background-color: #007bff; color: white; border-radius: 8px; font-weight: 600;}
    .stButton>button:hover {background-color: #0056b3; color: white;}
    </style>
    """, unsafe_allow_html=True)

    st.title("☁️ CloudForge")
    st.markdown("#### Provisionamento automatizado com Terraform CDK (Python)")

    st.sidebar.header("⚙️ Configurações")
    name = st.sidebar.text_input("Nome do projeto", "demo")
    provider = st.sidebar.selectbox("Provider", ["docker", "kind"])
    image = st.sidebar.text_input("Imagem base (Docker)", "nginx:latest")
    internal_port = st.sidebar.number_input("Porta interna", 1, 65535, 80)
    external_port = st.sidebar.number_input("Porta externa", 1, 65535, 8080)
    application = st.sidebar.selectbox("Tipo de aplicação", ["api", "worker", "service"])

    st.sidebar.markdown("---")
    deploy_button = st.sidebar.button("🚀 Executar Deploy")

    st.markdown("### 📜 Logs do Terraform")
    global placeholder
    placeholder = st.empty()

    if deploy_button:
        deploy_stack(name, provider, image, internal_port, external_port, application)

    st.markdown("---")
    st.caption("💡 Desenvolvido com Terraform CDKTF + Streamlit • por Ricardo")


if __name__ == "__main__":
    main()
