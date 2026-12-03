from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL
import logging
logger=logging.getLogger(__name__)

class ConfPeerPriority(ApplianceMgmt):
    def __init__(self):
        super(ConfPeerPriority, self).__init__(["Configuration", "Peer Priority"])
        self.el = self.be.el['vxoa_conf_peer_priority']
        self.tb(index=self.el['table peer_name'])

    def parseRest(self, rest):
        results = []
        for entry in list(rest['peerlist'].values()):
            peer_name = entry['self']
            weight = str(entry['peer_weight'])
            results.append([peer_name,weight])
        logger.info("Peer Priority: %s" % results)
        return results