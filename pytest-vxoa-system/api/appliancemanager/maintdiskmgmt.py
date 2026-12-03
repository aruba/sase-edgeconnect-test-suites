from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL

class DiskMgmt(ApplianceMgmt):
    def __init__(self):
        super(DiskMgmt, self).__init__(["Maintenance", "Disk Management"])
        self.el = self.be.el['vxoa_maintenance_diskmgmt']
        self.tb(index=self.el['table slot_id'])
    
    def parseDiskRest(self, other_app='no'):
        rest_data = applianceGet(RestURL.DISKS, other_app)
        results = {'table':[], 'image':rest_data['diskImage']}
        for entry in list(rest_data['disks'].values()):
            if 'RAID' in rest_data['controller']['0']['configuration']:
                rebuild = 'COMPLETE' if entry['percent_complete'] == 100 else "{0}%".format(entry['percent_complete'])
            else:
                rebuild = ''
            removable = 'yes' if entry['is_removable'] else 'no'
            if entry['pair'] == -1:
                results['table'].append([entry['self'],entry['status'],rebuild,str(entry['size']),entry['serial_num'],removable])
            else:
                results['table'].append([entry['self'],str(entry['pair']),entry['status'],rebuild,str(entry['size']),entry['serial_num'],removable])
        return results
