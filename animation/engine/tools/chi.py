"""chi.py: il nome che sta davanti a una battuta nei sottotitoli (da rivedere a ogni parte nuova, prima di montarla)"""
NOMI = dict(mbaku="M'Baku", shangchi='Shang-Chi', mj='MJ', shalla='Shalla-Bal', parker='Peter', maker='Uomo', corretto='Uomo',
            vecchio='Vecchio', vecchio2='Vecchio', bimbo='Bambino', bimba='Bambina')
def nome(chi): return NOMI.get(chi, chi.capitalize())
