import os
from astropy.io import fits
import astropy.units as u
from astropy.coordinates import SkyCoord, Galactic, get_body_barycentric
from astropy.time import Time, TimeDelta
import numpy as np
from matplotlib.path import Path

BASE = os.environ.get('PBH_DIR', '.')

def filterEarthSamp():

    for i in range (2):

        #make hdu list for photon files
        hdul=fits.open(os.path.join(BASE, 'fermi_data_training', f'lat_photon_weekly_w{118+i}_p305_v001.fits'))
        data=hdul['EVENTS'].data

        #convert ra dec coordinates of photons to galactic lattitude
        gal_lat=SkyCoord(ra=data['RA']*u.deg, dec=data['DEC']*u.deg, frame='icrs').transform_to(Galactic()).b.deg
        condition=(gal_lat>10)|(gal_lat<-10)

        #make zenith angle, galactic lattitude, and cosmic ray boolean condition
        keep = (data['ZENITH_ANGLE'] < 90) & (data['EVENT_CLASS'][:, 7]) & (condition)
        header = hdul['EVENTS'].header

        #only add photons that satisfy condition
        filtered_data = data[keep]

        #make hdu list for sc files
        hdul1=fits.open(os.path.join(BASE, 'fermi_spacecraft_training', f'lat_spacecraft_weekly_w{118+i}_p310_v001.fits'))
        sc_data=hdul1['SC_DATA'].data

        #SAA polygon vertices
        saa_vertices=[(40.0, -35.0), (20.0, -15.0), (-20.0, -20.0), (-45.0, -25.0), (-55.0, -40.0), (-45.0, -50.0), (0.0, -45.0), (40.0, -35.0)]
        saa_path = Path(saa_vertices)

        #convert longitude from 0-360 to -180-180 for flagging while inside polygon intervals
        lons = np.where(sc_data['LON_GEO'] > 180, sc_data['LON_GEO'] - 360, sc_data['LON_GEO'])
        coords = np.column_stack((lons, sc_data['LAT_GEO']))
        in_saa = saa_path.contains_points(coords)

        #make data qual, lat config, rock angle, and in SAA boolean condition
        is_good = (sc_data['DATA_QUAL']>0) & (sc_data['LAT_CONFIG']==1) & (np.abs(sc_data['ROCK_ANGLE'])<52) & (~in_saa)

        #sets every 30-second interval to 1 (true) or 0 (false) depending on condition satisfaction
        #finds where transition ocurrs by computing difference between adjacent intervals
        diff = np.diff(is_good.astype(int))

        #make array for start and stop indeces for valid intervals
        starts = np.where(diff == 1)[0] + 1
        stops = np.where(diff == -1)[0]

        #handles edge cases by setting very first index to a start marking and very last to an end marking
        if is_good[0]: starts = np.insert(starts, 0, 0)
        if is_good[-1]: stops = np.append(stops, len(is_good) - 1)

        #makes good-time-interval list of start and stop intervals corresponding to actual sc data
        gti_start = sc_data['START'][starts]
        gti_stop = sc_data['STOP'][stops]

        #make hdul-format columns of gti's
        col1 = fits.Column(name='START', format='D', unit='s', array=gti_start)
        col2 = fits.Column(name='STOP', format='D', unit='s', array=gti_stop)
        gti = fits.BinTableHDU.from_columns([col1, col2], name='GTI')

        #initial list for valid photons
        time_filter = np.zeros(len(filtered_data), dtype=bool)

        #sets photons only within gti's to valid
        for start, stop in zip(gti_start, gti_stop):
            time_filter |= (filtered_data['TIME'] >= start) & (filtered_data['TIME'] <= stop)

        final_filtered_data = filtered_data[time_filter].copy()

        #check how many intervals failed conditions
        rock = np.sum(np.abs(sc_data['ROCK_ANGLE'])>52)
        print(f"Total intervals: {len(sc_data)}")
        print(f"Intervals with bad rock angle: {rock}")

        fermi_x=np.interp(final_filtered_data['TIME'], sc_data['START'], sc_data['SC_POSITION'][:, 0])
        fermi_y=np.interp(final_filtered_data['TIME'], sc_data['START'], sc_data['SC_POSITION'][:, 1])
        fermi_z=np.interp(final_filtered_data['TIME'], sc_data['START'], sc_data['SC_POSITION'][:, 2])
        fermi_epoch = Time(51910.0, format='mjd', scale='utc')
        photon_times = fermi_epoch+TimeDelta(final_filtered_data['TIME'], format='sec')
        all_photon_coords = SkyCoord(ra=final_filtered_data['RA']*u.deg, dec=final_filtered_data['DEC']*u.deg, frame='icrs')
        earth_xyz = get_body_barycentric('earth', photon_times, ephemeris='builtin').xyz.to(u.m).value
        sc_xyz = np.vstack([fermi_x, fermi_y, fermi_z])
        n_hat = all_photon_coords.cartesian.xyz.value
        delay = ((earth_xyz + sc_xyz) * n_hat).sum(axis=0) / 299792458.0
        corr_times = final_filtered_data['TIME'] + delay
        new_cols = [fits.Column(name=c.name, format=c.format, unit=c.unit, array=final_filtered_data[c.name]) for c in final_filtered_data.columns]
        new_cols.append(fits.Column(name='BARYCENTRIC_TIME', format='D', unit='s', array=corr_times))
        new_events_hdu = fits.BinTableHDU.from_columns(new_cols, header=header, name='EVENTS')

        #constructs new hdul with new events table and gti intervals
        new_hdul = fits.HDUList([hdul[0], new_events_hdu, gti])

        #create filtered .fits file
        new_hdul.writeto(os.path.join(BASE, f'filtered_week_{118+i}.fits'), overwrite=True)

        hdul.close()
        hdul1.close()

if __name__ == "__main__":
    filterEarthSamp()
