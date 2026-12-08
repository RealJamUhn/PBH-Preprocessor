from astropy.io import fits
import matplotlib.pyplot as plt
import numpy as np
import os

BASE = os.environ.get('PBH_DIR', '.')

def rawAbundanceEnergy():

    #retrieve energy values, photon counts, and photon energy levels
    hdul=fits.open(os.path.join(BASE, 'fermi_data_training', 'lat_photon_weekly_w031_p305_v001.fits'))
    data=hdul['EVENTS'].data
    times=data['TIME']
    energy=data['ENERGY']

    #create double-plot figure
    fig, (p1, p2) = plt.subplots(1, 2, figsize=(12, 6))

    #construct both abundance-time and energy level-time histograms with certain amount of bars across entire spread
    p1.hist(times, bins=500, histtype='step', color='blue')
    p1.set_xlabel('Time (MET)')
    p1.set_ylabel('Counts')
    p2.hist(energy, bins=50000, histtype='step', color='red')
    p2.set_xlabel('Energy (MeV)')
    p2.set_ylabel('Counts')
    p2.set_xlim(100, 5000)
    hdul.close()
    plt.show()

def b4After():

    #create double-plot figure
    fig, (p1, p2) = plt.subplots(1, 2, figsize=(12, 6))
    all_times=[]
    for i in range (2):

        #combine time markings for every photon before filtering
        hdul=fits.open(os.path.join(BASE, 'fermi_data_training', f'lat_photon_weekly_w{118+i}_p305_v001.fits'))
        times=hdul['EVENTS'].data['TIME']
        all_times.extend(times)
        hdul.close()

    #construct histogram
    p1.hist(all_times, bins=20160, histtype='stepfilled', color='red')
    p1.set_xlabel('Time (MET, s)')
    p1.set_ylabel('Counts')
    p1.set_ylim(0, 500)

    all_times=[]
    for i in range (2):

        #combine time markings for every photon after filtering
        hdul=fits.open(os.path.join(BASE, f'filtered_week_{118+i}.fits'))
        times=hdul['EVENTS'].data['BARYCENTRIC_TIME']
        all_times.extend(times)
        hdul.close()
    
    #construct histogram
    p2.hist(all_times, bins=20160, histtype='stepfilled', color='red')
    p2.set_xlabel('Barycentric time (s)')
    p2.set_ylabel('Counts')
    p2.set_ylim(0, 500)
    plt.show()

if __name__ == "__main__":
    b4After()
