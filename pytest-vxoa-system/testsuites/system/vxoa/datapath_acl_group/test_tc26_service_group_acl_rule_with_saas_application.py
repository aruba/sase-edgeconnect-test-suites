import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.service_group,
    pytest.mark.test_tc26_serivce_group_acl_rule_with_saas_application,
    pytest.mark.skip()
]
class Test26ServiceGroupAclRuleWithSaasApplication(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61470: Testcase to configure acl rule along with saas application for service group
    Author: mchavda
    Category/group: acl_group, address_group, service_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/60,85,86
    Test steps:
    1. Add default route on TGA1 to datapath interface(eth1)
    2. Add default subnet on ECVB that will forward traffic to internet
    3. Enable SaaS optimization and configure encrypt policy
    4. Configure SaaS UDA(CiscoTest)
    5. Configure src address group(TGA1), dst address group(cisco ip) and dst service group(443)
    6. Configure ACL policy with address group and service group
    7. Configure default BIO(CatchAll)
    8. Configure Route policy, user ACL policy(ACL1)
    9. Send openssl traffic
    10. Verify flow details
    11. Remove all configuration
    """
    def init(self):
        self.acl_data = {"src_addrgrp_groups": self.src_add_grp, "dst_addrgrp_groups": self.dst_add_grp,
                         "dst_srvcgrp_groups": self.sg_name1}
        self.internet_ip = self.drive_data["internet_ip"][0]
        self.saas_id = self.drive_data["saas_id"][0]
        self.appName = self.drive_data["saas_appname"][0]
        self.domain_ping = self.drive_data["app1_domain"][0]
        self.subnet_1 = '.'.join(self.drive_data['app1_ip1'][0].split(".")[:3]) + ".0/24"
        self.reachableIp_1 = self.drive_data['app1_ip1'][0]
        self.subnet_2 = '.'.join(self.drive_data['app1_ip1'][1].split(".")[:3]) + ".0/24"
        self.reachableIp_2 = self.drive_data['app1_ip1'][1]

    def test_tc26_serivce_group_acl_rule_with_saas_application(self):
        self.src_sess1.execute("ip route add default via {} dev eth1".format(self.tb_params['ecva-lan0']))
        self.addSubnet()
        self.setUpOptimizingSaaSServices()
        data = [{"subnet": self.subnet_1, "reachableIp": self.reachableIp_1, "pingMethod": "TCP", "pingPort": 443}]
        self.addUserdefinedSaasApplication(app_name=self.appName, saasid=self.saas_id, domain=self.appName, address=data)
        self.configureAddressGroup(name=self.src_add_grp, includedIps=[self.flow_src_ip1])  # self.flow_dst_ip1
        self.configureAddressGroup(name=self.dst_add_grp, includedIps=[self.subnet_1, self.subnet_2])  # self.flow_dst_ip1
        self.configureServiceGroup(name=self.sg_name1, protocol=self.protocol_tcp,
                                   includedPorts=[self.drive_data["http_port"][0]])
        time.sleep(70)
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        self.addAclPolicy(self.sp1, acl_name=self.acl_name, priority=self.acl_prio51, data=self.acl_data)
        time.sleep(60)
        self.addRoutePolicy(self.sp1, self.route_map_prio)
        time.sleep(150)

        self.sendOpensslTraffic(domain=self.domain_ping)
        time.sleep(5)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.route_map_prio, self.acl_prio51)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain',
             'value': self.domain_ping + " " + self.flow_dst_domain},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group',
             'value': self.src_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group',
             'value': self.dst_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': self.sg_name1.lower()}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_ping, sp=self.sp1, port=443,
                                          multiple_details=True, expected_flow_details=expected_flow_details,
                                          ended_flow=True, end_time='5m'))

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain',
             'value': self.domain_ping + " " + self.flow_dst_domain},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecva_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecva_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group',
             'value': self.dst_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group',
             'value': self.src_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': self.sg_name1.lower()},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_ping, sp=self.sp2, port=443,
                                          multiple_details=True, expected_flow_details=expected_flow_details,
                                          ended_flow=True, end_time='5m'))

    def after(self):
        self.src_sess1.execute("ip route del default via {} dev eth1".format(self.tb_params['ecva-lan0']))
        self.deleteGmsUserdefinedSaasApplication(saasid=self.saas_id)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.delSubnets()
        self.setUpOptimizingSaaSServices(enable=False, ping_interface='default')
