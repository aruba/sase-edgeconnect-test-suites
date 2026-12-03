import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_saas_uda_temp import *

pytestmark = [
    pytest.mark.systemtest_saas_user_define_application,
    pytest.mark.systemtest_saas_user_define_application_vrf,
    pytest.mark.test_tc11_CFD_saas_opt_testcase
]
class TestCFDSaasRouteNotAdvertise(SystemVxoaSaasUdaTemp, TestCase):
    """
    VXOA-62345: TE-948 CFD - SaaS Opt test cases to be covered
    author: mchavda
    Test steps:
    1. Create BIO with hub and spoke topology, break out locally -> Backhual via overaly.
    2. Apply newly created bio to both (ecva(Spoke) and ecvb(Hub))
    3. Enable saas optimisation for ecvb(Hub)
    4. Enable optimize and advertise for ServiceNow application, set RTT threshold to 100 on ecvb(Hub)
    5. Verify learned route from ecvb(Hub) site to ecva(Spoke)
    6. Verify TCP traffic from tga1 to servicenow.com, traffic will breakout locally(Passthrough_Inet1_Catchall)
    7. Enable saas optimisation for ecva(Spoke)
    8. Verify TCP traffic from tga1 to servicenow.com, traffic will breakout locally(Passthrough_Inet1_Catchall)
    9. Enable optimize and advertise for ServiceNow application, set RTT threshold to 10 on ecva(spoke)
    10. Verify TCP traffic from tga1 to servicenow.com, traffic will breakout locally(Passthrough_Inet1_Catchall)
    11. set RTT threshold to 1 on ecva(spoke)
    12. Verify TCP traffic from tga1 to servicenow.com, traffic will go backhaul via overlay and hairpin2
    13. Restore configuration in after method
    """
    def init(self):
        self.hub_site = False

    def test_tc11_CFD_saas_opt_testcase(self):
        self.step.genStep("Create a BIO and Apply")
        data = {
            "name": self.BIO1,
            "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []},
            'match': {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
            "wanPorts": {"primary": [self.MPLS1, self.INET1], "backup": [], "multiCrossConnect": {}, "secondary": []},
            "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"], "localBreakout": {"primary": [self.INET1], "backup": []}}
        }
        self.createBIO(BIOdetail=data)
        self.applyOverlayWithHub()
        self.setUpOptimizingSaaSServices(sps=[self.sp2], rtt_interval=60)
        self.changeSaasOptimizeAdvertiseOnAppliance(sps=[self.sp2], client_enabled=True, advertise_value=True, rtt_threshold=100, appName=self.appName_13)
        time.sleep(250)
        self.verify_routes(self.sp1, self.subnet_20, learned=True, appname='', state='UP', saasid=self.saasid_13, peername='autovrf3-ecvb', learnedfrom=self.tb_params['ecvb_wan0_ip'])
        self.verify_routes(self.sp1, self.subnet_201, learned=True, appname='', state='UP', saasid=self.saasid_13, peername='autovrf3-ecvb', learnedfrom=self.tb_params['ecvb_wan0_ip'])
        self.sendTraffic(domain=self.reachableIp_20)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '20001 (ACL: 1000)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.passthrough_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.passthrough_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': self.appName_13 + " " + self.drive_data['flow_dst_domain'][2]}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.reachableIp_20, sp=self.sp1, port=443, multiple_details=True, expected_flow_details=expected_flow_details))

        self.setUpOptimizingSaaSServices(sps=[self.sp1], rtt_interval=60)
        time.sleep(100)
        self.verify_routes(self.sp1, self.subnet_20, learned=True, appname=self.appName_13, state='UP', saasid=self.saasid_13, peername='autovrf3-ecvb', learnedfrom=self.tb_params['ecvb_wan0_ip'])
        self.verify_routes(self.sp1, self.subnet_201, learned=True, appname=self.appName_13, state='UP', saasid=self.saasid_13, peername='autovrf3-ecvb', learnedfrom=self.tb_params['ecvb_wan0_ip'])
        self.sendTraffic(domain=self.reachableIp_20)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '20001 (ACL: 1000)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.passthrough_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.passthrough_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': self.appName_13 + " " + self.drive_data['flow_dst_domain'][2]}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.reachableIp_20, sp=self.sp1, port=443, multiple_details=True, expected_flow_details=expected_flow_details))
        self.changeSaasOptimizeAdvertiseOnAppliance(sps=[self.sp1], client_enabled=True, advertise_value=True, rtt_threshold=10, appName=self.appName_13)
        time.sleep(100)
        self.verify_routes(self.sp1, self.subnet_20, learned=True, appname=self.appName_13, state='UP', saasid=self.saasid_13, peername='autovrf3-ecvb', learnedfrom=self.tb_params['ecvb_wan0_ip'])
        self.verify_routes(self.sp1, self.subnet_201, learned=True, appname=self.appName_13, state='UP', saasid=self.saasid_13, peername='autovrf3-ecvb', learnedfrom=self.tb_params['ecvb_wan0_ip'])
        self.sendTraffic(domain=self.reachableIp_20)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '20001 (ACL: 1000)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.passthrough_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.passthrough_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': self.appName_13 + " " + self.drive_data['flow_dst_domain'][2]}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.reachableIp_20, sp=self.sp1, port=443, multiple_details=True, expected_flow_details=expected_flow_details))

        self.changeSaasOptimizeAdvertiseOnAppliance(sps=[self.sp1], client_enabled=True, advertise_value=True, rtt_threshold=1, appName=self.appName_13)
        time.sleep(100)
        self.sendTraffic(domain=self.reachableIp_20)
        expected_flow_details1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '20001 (ACL: 1000)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': self.appName_13 + " " + self.drive_data['flow_dst_domain'][2]}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.reachableIp_20, sp=self.sp1, port=443, multiple_details=True, expected_flow_details=expected_flow_details1))

        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': 'Enforce Overlay (Catchall)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': self.appName_13 + " " + self.drive_data['flow_dst_domain'][2]}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.reachableIp_20, sp=self.sp2, port=443, multiple_details=True, expected_flow_details=expected_flow_details2))

    def createBIO(self, BIOdetail):
        self.step.genStep("Creating overlays")
        self.ol_id = self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")

    def applyOverlayWithHub(self):
        self.step.genStep("Apply BIO with Hub configuration on appliance")
        self.beyond_87 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '8.7')
        if self.beyond_87:
            # remove hub and apply mesh
            self.step.genStep("Restore all appliances to Role Mesh.")
            list(map(lambda id: postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % id, {"id": id, "networkRole": 0}), self.nepks))
            # set hub
            self.step.genStep("Set appliance %s to Role Hub." % self.nepks[1])
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[1], {"id": self.nepks[1], "networkRole": 1})
            self.hub_site = True
        self.gmsrest.addApplyOverlays(nepk=self.nepks, overlayid=self.ol_id)

    def after(self):
        self.setUpOptimizingSaaSServices(sps=self.sps, enable=False, rtt_interval=60)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays(id=self.ol_id)
        if self.hub_site:
            list(map(lambda id: postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % id, {"id": id, "networkRole": 0}), self.nepks))
