from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL
import time

class ConfAppGroup(ApplianceMgmt):
    def __init__(self):
        super(ConfAppGroup, self).__init__(["Configuration", "Application Groups"])
        self.ens = self.el = self.be.el['vxoa_conf_app_group']
        time.sleep(3)
        self.tb(index=self.ens['table hdr_grp_name'])
    
    def getAGTable(self):
        """
        Get application groups with sorted applications
        return: [[grp_name1, "app1,app2"], [grp_name2, "app3,app4"], ...]
        """
        new_table = []
        raw_table = self.tb.data()
        list(map(lambda x: new_table.append([x[0], ','.join(sorted(x[1].split(', ')))]), raw_table))
        return new_table
    
    def parseAGRest(self, other_app='no'):
        """
        Get application groups by REST URL
        Return: [[grp_name1, "app1,app2"], [grp_name2, "app3,app4"], ...]
        """
        rest_data = applianceGet(RestURL.APPLICATION_TAGS, other_app)
        result = []
        list(map(lambda x: result.append([x, ','.join(sorted(rest_data[x].keys()))]), list(rest_data.keys())))
        return result
