import os
import requests
from bs4 import BeautifulSoup
import random
from pathlib import Path
import re

BASE = os.environ.get('PBH_DIR', '.')

def samp20Photon():

    random.seed(0)
    
    url = "https://heasarc.gsfc.nasa.gov/FTP/fermi/data/lat/weekly/photon/"
    response=requests.get(url)
    soup=BeautifulSoup(response.text, 'html.parser')

    #collect all .fits files from url
    all_files=[node.get('href') for node in soup.find_all('a') if node.get('href', '').endswith('.fits')]

    #create directory
    os.makedirs(os.path.join(BASE, "fermi_data_training"), exist_ok=True)

    #iterate through all files and collect a stratified random sample
    for i in range(0, len(all_files), 5):
        filename = random.choice(all_files[i:i+5])
        print("Downloading "+filename)
        save_path=os.path.join(BASE, "fermi_data_training", filename)
        r=requests.get(url+filename, stream=True, timeout=60)
        r.raise_for_status()
        with open(save_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

def samp20SC():
    url = "https://heasarc.gsfc.nasa.gov/FTP/fermi/data/lat/weekly/spacecraft/"
    response=requests.get(url)
    soup=BeautifulSoup(response.text, 'html.parser')

    #collect all .fits files from url
    all_files=[node.get('href', '') for node in soup.find_all('a') if node.get('href', '').endswith('.fits')]
    sc_by_week = {int(re.search(r'_w(\d{3})_', f).group(1)): f for f in all_files}

    #create directory
    os.makedirs(os.path.join(BASE, "fermi_spacecraft_training"), exist_ok=True)

    #create list of every .fits path in SC files
    p=list(Path(BASE, 'fermi_data_training').glob('*.fits'))

    for path in sorted(p):
        num=int(re.search(r'_w(\d{3})_', path.name).group(1))
        filename = sc_by_week[num]
        print("Downloading "+filename)
        save_path=os.path.join(BASE, "fermi_spacecraft_training", filename)
        r=requests.get(url+filename, stream=True, timeout=60)
        r.raise_for_status()
        with open(save_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

if __name__ == "__main__":
    samp20Photon()
    samp20SC()
