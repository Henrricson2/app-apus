"""Crea el primer administrador desde la consola; no expone ningún registro público.

    python -m backend.auth.bootstrap
    python -m backend.auth.bootstrap --name "Nombre" --email correo@dominio.com
"""
import argparse
import getpass

from .. import config
from ..database import connect, init_database
from ..errors import AppError
from . import models, service


def create_admin(name, email, password):
    user = service.create_user(name, email, password, 'admin')
    with connect() as connection:
        models.adopt_orphan_budgets(connection)   # los presupuestos previos quedan a nombre del administrador
    return user


def prompt_for_admin(name=None, email=None):
    """Pide los datos por consola hasta lograr crear el administrador."""
    print('Creación del administrador inicial')
    while True:
        try:
            name = name or input('Nombre completo: ').strip()
            email = email or input('Correo electrónico: ').strip()
            password = getpass.getpass(f'Contraseña (mínimo {config.MIN_PASSWORD_LENGTH} caracteres): ')
            if password != getpass.getpass('Repite la contraseña: '):
                print('Las contraseñas no coinciden.\n')
                continue
            user = create_admin(name, email, password)
            print(f"Administrador creado: {user['email']}")
            return user
        except AppError as error:
            print(f'No se pudo crear el usuario: {error.message}\n')
            name = email = None


def main():
    parser = argparse.ArgumentParser(description='Crea un administrador local.')
    parser.add_argument('--name')
    parser.add_argument('--email')
    args = parser.parse_args()
    init_database()
    prompt_for_admin(args.name, args.email)


if __name__ == '__main__':
    main()
