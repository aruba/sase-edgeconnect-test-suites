import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_saas_uda_temp import *

pytestmark = [
    pytest.mark.systemtest_saas_user_define_application,
    pytest.mark.systemtest_saas_user_define_application_vrf,
    pytest.mark.test_tc09_CFD_saas_route_not_advertise
]
class TestCFDSaasRouteNotAdvertise(SystemVxoaSaasUdaTemp, TestCase):
    """
    VXOA-61597: VXOA-58020 CFD - Verifying if SaaS routes are not advertised to routing peers
    author: mchavda
    """
    def init(self):
        self.ip_address_11 = [self.reachableIp_19]
        self.app_list_11 = [
            {"subnet": self.subnet_19, "reachableIp": self.reachableIp_19, "pingMethod": "TCP", "pingPort": 443}]

    def test_tc09_CFD_saas_route_not_advertise(self):
        self.step.genStep("Add uda named CiscoTest:")
        self.addUserdefinedSaasApplication(self.appName_11, self.saasid_11, self.domain_11, self.app_list_11)
        self.synchronizeApplianceConfiguration()
        self.verifyAppSync(self.sp1, saas_id=self.saasid_11)
        self.verifyAppSync(self.sp2, saas_id=self.saasid_11)

        self.changeSaasOptimizeAdvertiseOnAppliance(sps=self.sps, client_enabled=True, advertise_value=True,
                                                    rtt_threshold=200, appName=self.appName_11)
        self.verifyAppMonitor(self.sp1, app=self.appName_11, domain=self.domain_11, ip_addr=self.ip_address_11)
        self.verifyAppMonitor(self.sp2, app=self.appName_11, domain=self.domain_11, ip_addr=self.ip_address_11)
        time.sleep(300)
        self.sendTraffic(domain=self.domain_11_ping)
        time.sleep(5)

        if self.beyond9000:
            self.dns11 = {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain',
                   'value': self.domain_11_ping + " " + self.flow_dst_domain}
            if self.beyond9520:
                self.dns11 = {'section': 'AVC/DNS', 'sub_section': 'DNS',
                              'flow_field': 'First Packet Dst Domain',
                              'value': self.domain_11_ping}
        else:
            self.dns11 = {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'IP2 Domain',
                   'value': self.domain_11_ping}

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_11_ping + " " + self.flow_dst_domain},
            self.dns11,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName_11},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_11_ping, sp=self.sp1, port=443,
                                          multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_11_ping + " " + self.flow_dst_domain},
            self.dns11,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName_11},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_11_ping, sp=self.sp2, port=443,
                                          multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.interfaceConfig(self.sp1, interface=self.dep_interfaces[1], state=True)
        time.sleep(180)
        # local route should be learned on SP1
        self.verify_routes(self.sp1, self.subnet_19, learned=False, appname=self.appName_11, state='UP', saasid=self.saasid_11)
        # SP2 Advertised learned routes to SP1
        self.verify_routes(self.sp1, self.subnet_19, learned=True, appname=self.appName_11, state='UP', saasid=self.saasid_11,
                           peername=self.sp2['name'], learnedfrom=self.tb_params['ecvb_wan0_ip'])
        # local route should be learned on SP2
        self.verify_routes(self.sp2, self.subnet_19, learned=False, appname=self.appName_11, state='UP', saasid=self.saasid_11)
        # SP1 Advertised learned routes to SP2
        self.verify_routes(self.sp2, self.subnet_19, learned=True, appname=self.appName_11, state='UP', saasid=self.saasid_11,
                           peername=self.sp1['name'], learnedfrom=self.tb_params['ecva_wan0_ip'])

        self.configure_router_id(self.allspsessions[1], self.router_id2)
        time.sleep(30)
        self.check_saas_route(self.allspsessions[1], self.subnet_19)

    def after(self):
        self.configure_router_id(self.allspsessions[1], self.router_id1)
        self.disable_ospf(self.allspsessions[1])
        self.deleteGmsUserdefinedSaasApplication(saasid=self.saasid_11)
        self.synchronizeApplianceConfiguration()
        self.verifyAppSync(self.sp1, saas_id=self.saasid_11, find=False)
        self.verifyAppSync(self.sp2, saas_id=self.saasid_11, find=False)
        self.interfaceConfig(self.sp1, interface=self.dep_interfaces[1], state=False)


