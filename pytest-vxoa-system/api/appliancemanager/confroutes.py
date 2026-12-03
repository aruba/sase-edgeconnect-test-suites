from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import RestURL,applianceGet
import logging
logger=logging.getLogger(__name__)

class ConfRoutes(ApplianceMgmt):
    def __init__(self):
        super(ConfRoutes, self).__init__(["Configuration", "Management Routes"])
        self.el = self.be.el['vxoa_conf_routes']
        self.mgmt_tb = self.tb
        
    def parseMgtRoutesRest(self, rest):
        results = []
        for entry in rest['mgmt']:
            metric = str(entry['metric']) if entry['metric'] else ''
            results.append([entry['prefix'], metric, entry['nexthop'], entry['ifname'], entry['source']])
        logger.info("Mgt Routes: %s" % results)
        return results
