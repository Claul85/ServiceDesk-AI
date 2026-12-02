"""Pruebas de validación y seguridad de la API sin necesitar modelos entrenados."""
import os
import unittest
os.environ['API_TOKEN'] = 'token-de-prueba'
from api import app

class APIPruebas(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_salud(self):
        r = self.client.get('/salud')
        self.assertEqual(r.status_code, 200)
        self.assertIn('modelos', r.json)

    def test_sin_credencial(self):
        r = self.client.post('/predecir', data={'texto': 'hola'})
        self.assertEqual(r.status_code, 401)

    def test_sin_entrada(self):
        r = self.client.post('/predecir', headers={'X-API-Key': 'token-de-prueba'})
        self.assertEqual(r.status_code, 400)

if __name__ == '__main__':
    unittest.main()
