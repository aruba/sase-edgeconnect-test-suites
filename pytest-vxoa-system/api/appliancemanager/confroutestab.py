from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import RestURL,applianceGet
import logging
logger=logging.getLogger(__name__)

class ConfRoutesTab(ApplianceMgmt):
    def __init__(self):
        super(ConfRoutesTab, self).__init__(["Configuration", "Routes"])
        self.el = self.be.el['vxoa_conf_routes_tab']
        self.tb(index=self.el['table subnet'])

    def parseRoutesTbRest(self, rest_data):
        results = []
        for data in rest_data['subnets']['entries']:
            sec_exclude = 'Yes' if data['state']['exclude'] == True else 'No'
            sec_advert = []
            if data['state']['advert']: sec_advert.append('Ecorg')
            if data['state']['advert_bgp']: sec_advert.append('BGP')
            if data['state']['advert_ospf']: sec_advert.append('OSPF')
            if data['state']['configured'] == True:
                tag = ('Tag%s' %data['config']['tag']) if 'tag' in list(data['config'].keys()) else ""
                comment = data['config']['comment'] if 'comment' in list(data['config'].keys()) else ""
            else:
                tag = ('Tag%s' %data['state']['tag']) if 'tag' in list(data['state'].keys()) else ""
                comment = data['state']['community'] if 'comment' in list(data['state'].keys()) else ""
            results.append([data['state']['prefix'],data['state']['nextHop'],data['state']['ifName'],data['state']['state'],sec_exclude,', '.join(sec_advert),tag,comment])
        return results 
