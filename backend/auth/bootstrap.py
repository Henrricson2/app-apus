"""Crea el primer administrador local; no expone ningún registro público."""
import argparse
import getpass

from ..database import init_database
from .service import create_user


def main():
    parser = argparse.ArgumentParser(description='Inicializa el administrador local.')
    parser.add_argument('--name', required=True)
    parser.add_argument('--email', required=True)
    args = parser.parse_args()
    password = getpass.getpass('Contraseña inicial (mínimo 10 caracteres): ')
    init_database()
    create_user(args.name, args.email, password, 'admin')
    print('Administrador creado correctamente.')


if __name__ == '__main__':
    main()
