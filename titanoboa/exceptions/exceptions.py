import os


class TitanoboaAIExceptionExplainer:
    """
    Utilitário para explicar qualquer tipo de exceção (nativa ou de terceiros) utilizando IA (Mistral).
    """

    @staticmethod
    def explain(exception: BaseException) -> str:
        """
        Retorna uma explicação gerada por IA (Mistral) para o erro fornecido.
        Requer a variável de ambiente MISTRAL_API_KEY configurada.
        """
        # Tenta buscar do cache caso esse erro já tenha sido explicado antes
        cached = getattr(exception, "_ai_explanation", None)
        if cached is not None:
            return cached

        try:
            try:
                from mistralai.client import Mistral
            except ImportError:
                from mistralai import Mistral
        except ImportError:
            return (
                "Para usar a explicação via IA, instale o pacote: pip install mistralai"
            )

        api_key = os.environ.get("MISTRAL_API_KEY")
        if not api_key:
            return "Variável de ambiente MISTRAL_API_KEY não encontrada."

        try:
            client = Mistral(api_key=api_key)
            error_type = type(exception).__name__
            error_msg = str(exception)

            prompt = (
                f"Você é um assistente de desenvolvimento Python super experiente. "
                f"Explique de forma clara, sintética, didática e em português o que significa este erro e como resolvê-lo:\n\n"
                f"Exceção: {error_type}\n"
                f"Mensagem: {error_msg}"
            )

            response = client.chat.complete(
                model="mistral-large-latest",
                messages=[{"role": "user", "content": prompt}],
            )

            explanation = response.choices[0].message.content

            # Tenta salvar no próprio objeto de exceção como cache (pode falhar em exceções nativas em C)
            try:
                setattr(exception, "_ai_explanation", explanation)
            except AttributeError:
                pass

            return explanation
        except Exception as e:
            return f"Não foi possível obter a explicação da IA no momento. Detalhe: {e}"


class TitanoboaAIExplainedError(Exception):
    """
    Exceção que encapsula qualquer outro erro e fornece automaticamente
    uma mensagem formatada contendo o erro original e a explicação da IA.
    """

    def __init__(self, original_exception: BaseException) -> None:
        self.original_exception = original_exception
        self.error_type = type(original_exception).__name__
        self.error_message = str(original_exception)
        self.explanation = TitanoboaAIExceptionExplainer.explain(original_exception)

        formatted_message = (
            f"\n\n[{self.error_type}] {self.error_message}\n"
            f"--------------------------------------------------\n"
            f"🤖 Explicação da IA (Mistral):\n{self.explanation}\n"
        )
        super().__init__(formatted_message)


class TitanoboaError(Exception):
    """
    Exceção base para o framework Titanoboa.
    Todas as exceções personalizadas da biblioteca devem herdar desta classe.
    Isso permite que os usuários capturem todos os erros do Titanoboa em um único bloco 'except'.
    """

    def __init__(self, *args: object) -> None:
        super().__init__(*args)
        self._ai_explanation: str | None = None

    def explain(self) -> str:
        """
        Retorna uma explicação gerada por IA (Mistral) para o erro.
        Requer a variável de ambiente MISTRAL_API_KEY configurada.
        """
        return TitanoboaAIExceptionExplainer.explain(self)


class ConfigurationError(TitanoboaError):
    """
    Lançada quando ocorre um erro relacionado à configuração ou inicialização de
    algum componente do framework (ex: parâmetros inválidos, falta de dependências).
    """

    pass


class ValidationError(TitanoboaError):
    """
    Lançada quando a validação de um dado, payload ou objeto falha dentro do
    ecossistema do Titanoboa.
    """

    pass
