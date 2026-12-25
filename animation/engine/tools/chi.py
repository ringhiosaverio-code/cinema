"""chi.py: il nome che sta davanti a una battuta nei sottotitoli (da rivedere a ogni parte nuova, prima di montarla)"""
NOMI = dict(mbaku="M'Baku", shangchi='Shang-Chi', mj='MJ', shalla='Shalla-Bal', parker='Peter', maker='Uomo', corretto='Uomo',
            vecchio='Vecchio', vecchio2='Vecchio', bimbo='Bambino', bimba='Bambina',
            rossa='Ragazza', legato='Tony', guercia='La Guercia', mirela2='Mirela', g3='Vigilante', **{'coro:campo': 'Coro'})
def nome(chi): return NOMI.get(chi, chi.capitalize())
# where the name would say more than the picture does: (scene, line id) -> what is written instead
VELATI = {('801', '801.8'): 'Mystica', ('502', '502.3'): 'Voce', ('502', '502.9'): 'Al telefono', ('304', '304.3'): 'Bambina', ('304', '304.5'): 'Bambina'}
def chi_parla(n, l): return VELATI.get((str(n), l.get('id'))) or nome(l['who'])
