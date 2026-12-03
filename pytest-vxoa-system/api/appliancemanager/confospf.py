import lab_credentials
from api.appliancemanager.appliancemgmt import ApplianceMgmt
import logging
logger=logging.getLogger(__name__)
from api.common.appliancerestsession import applianceGet, RestURL, appliancePostByIndex, applianceGetByIndex
from api.common.table import Table as NewStyleTable

class ConfOspf(ApplianceMgmt):
    def __init__(self):
        super(ConfOspf, self).__init__(["Configuration", "OSPF"])
        self.el = self.be.el['vxoa_conf_ospf']
        self.tb(index=self.el['table intf_interface'])
        self.tb_nb = NewStyleTable(table=self.el['text tb_neighbor_ctn'])
        self.tb_nb(index=self.el['table nbr_router_id'])
        self.disable_ospf_cfg = {"enable":'false',"redistBgp":'false',"redistLocal":'false',"redistSubnetShare":'false',"routerId":("0.0.0.0"),
                                    "bgpRedistMetricType":"2","localRedistMetricType":"2","subnetShareRedistMetricType":"2","bgpRedistMetric":0,
                                    "bgpRedistTag":0,"localRedistMetric":0,"localRedistTag":0,"subnetShareRedistMetric":0,"subnetShareRedistTag":0}
                                    
    def addStaticRoute(self, route, app):
        try:
            org_routes = applianceGetByIndex(RestURL.SUBNETS3_CONFIGURED, app)
        except IOError as e:
            org_routes = {}
            if e.code == 404:
                route_rd = {'prefix':{(lab_credentials.get('ip_3048') + '/24'): {'advert': False, 'advert_bgp': False, 'advert_ospf': True, 'nhop': {(lab_credentials.get('ip_0687')): {'interface': {'default': {'comment': 'VXOA-44683', 'dir':'ANY', 'metric':50}}}}}}}
        else:    
            route_rd = copy.deepcopy(org_routes)
            if 'prefix' not in route_rd:
                route_rd['prefix'] = {}
            route_rd['prefix'].update({(lab_credentials.get('ip_3048') + '/24'): {'advert': False, 'advert_bgp': False, 'advert_ospf': True, 'nhop': {(lab_credentials.get('ip_0687')): {'interface': {'default': {'comment': 'VXOA-44683', 'dir':'ANY', 'metric':50}}}}}})
        appliancePostByIndex(RestURL.SUBNETS3_CONFIGURED, route_rd, app)
        return org_routes
        
