from api.appliancemanager.appliancemgmt import ApplianceMgmt
import logging
logger=logging.getLogger(__name__)
from api.common.appliancerestsession import applianceGet, RestURL

class ConfBgp(ApplianceMgmt):
    def __init__(self):
        super(ConfBgp, self).__init__(["Configuration", "BGP"])
        self.el = self.be.el['vxoa_conf_bgp']
        self.tb(index=self.el['table peer'])
        
    def parseBgpRest(self,other_app='no'):
        rest = applianceGet(RestURL.BGP_CONFIG_NEIGHBOR, other_app)
        results = []
        for data in list(rest.values()):
            import_rtes = 'Yes' if data['import_rtes'] else 'No'
            results.append([str(data['self']),str(data['remote_as']),str(data['type']),import_rtes,data['password'],str(data['loc_pref']),str(data['med']),str(data['as_prepend']),str(data['ka']),str(data['hold'])])
        return results
        
    def parseconfigRest(self,other_app='no'):
        temp=[]
        get_rest = applianceGet(RestURL.BGP_CONFIG, other_app)
        temp.append([str(get_rest['enable']),str(get_rest['asn']),get_rest['rtr_id']])
        return temp
        
    def compareStatus(self,other_app='no'):
        rest = applianceGet(RestURL.BGP_CONFIG_NEIGHBOR, other_app)
        for data in list(rest.values()):
            status = bin(int(data['export_map']))[2:]
            logging.info("get the status value:%s" % status)
            app_result = ['0' * (9-len(status)) + status[0:9]]
        return app_result
    
        
        
