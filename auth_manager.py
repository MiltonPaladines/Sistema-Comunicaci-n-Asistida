from supabase import create_client, Client

SUPABASE_URL = ""
SUPABASE_KEY = ""


class AuthManager:

    def __init__(self):
        self.supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        self.usuario_actual = None

    def registrar_usuario(self, email: str, password: str):
        """Crea una nueva cuenta en Supabase."""
        try:
            res = self.supabase.auth.sign_up(
                {"email": email, "password": password}
            )
            if res.user:
                self.usuario_actual = res.user
                return True, res.user.id, "¡Registro exitoso!"
            return False, None, "No se pudo crear el usuario."
        except Exception as e:
            return False, None, f"Error en registro: {str(e)}"

    def iniciar_sesion(self, email: str, password: str):
        """Autentica al usuario y devuelve su UUID."""
        try:
            res = self.supabase.auth.sign_in_with_password(
                {"email": email, "password": password}
            )
            if res.user:
                self.usuario_actual = res.user
                return True, res.user.id, "¡Inicio de sesión exitoso!"
            return False, None, "Credenciales incorrectas."
        except Exception as e:
            return False, None, f"Error al iniciar sesión: {str(e)}"

    def obtener_id_usuario(self):
        """Devuelve el UUID del usuario logueado actualmente."""
        if self.usuario_actual:
            return self.usuario_actual.id
        return None