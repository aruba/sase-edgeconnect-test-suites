from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL
import logging
logger=logging.getLogger(__name__)

class ConfPppoe(ApplianceMgmt):
    def __init__(self):
        super(ConfPppoe, self).__init__(["Configuration", "PPPoE"])
        self.el = self.be.el['vxoa_conf_pppoe']
        self.tb(index=self.el['table def_pppoe'])

    def parseRest(self, rest, ppp):
        results = []
        #for entry in rest['ppp0'].values():
        self_ppp = rest[ppp]['self']
        eth = rest[ppp]['ETH']
        results.append([self_ppp,eth])
        logger.info("ppp: %s" % results)
        return results