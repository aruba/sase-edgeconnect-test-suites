from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import RestURL, applianceGet
import logging
logger=logging.getLogger(__name__)

class MonDnsCache(ApplianceMgmt):
    def __init__(self):
        super(MonDnsCache, self).__init__(["Monitoring", "DNS Cache"])
        self.el = self.be.el['vxoa_monitor_dns_cache']
        self.tb(index=self.el['table def_domain'])
        
    def getTunnelList(self,other_app='no'):
        get_results=[]
        tunnels = [x['alias'] for x in list(applianceGet(RestURL.TUNNELS, other_app).values())]
        logger.info("Tunnels: %s" % tunnels)
        for data in tunnels:
            if data != 'default' and data != 'pass-through' and data != 'pass-through-unshaped':
                logger.info("data: %s" % data)
                get_results.append(data)
                return get_results

