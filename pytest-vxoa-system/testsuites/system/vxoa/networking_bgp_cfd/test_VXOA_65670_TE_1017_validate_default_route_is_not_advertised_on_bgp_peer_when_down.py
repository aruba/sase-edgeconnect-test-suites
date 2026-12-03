import lab_credentials
import pytest
import re
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.test_VXOA_65670_TE_1017_validate_default_route_is_not_advertised_on_bgp_peer_when_down,
    pytest.mark.bgp_cfd_nonvrf
]
class test_VXOA_65670_TE_1017_validate_default_route_is_not_advertised_on_bgp_peer_when_down(SystemVxoaBGPCFD, TestCase):

    '''
    Steps:-
        1. Establish the BGP Session between Appliance and the VR
        2. Add the default route with the nexthop as eth1 interface
        3. Bring Down the eth1 interface from wanem
        4. Now Verify that default route is not advertised in the VR

    Category/group:BGP
    Feature:BGP
    CFD: VXOA-65670 & TE-1017
    Supported version: 9.1.0+
    author: vikas
    '''
    def init(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.testbed_details = GmsTestGlobals().getTestbed()
        self.vr2_sess = createSpecificVRInfo('VR2')
        self.appliance_config = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.bgp_config_appliance = {"remote_as": 200, 'n_ip': self.tb_params['VR2-G1'],
                                           'type': 'PE-router', 'lcl_interface': 'wan2','rtmap_inbound': 'default_rtmap_bgp_inbound_pe',
                                           'rtmap_outbound': 'default_rtmap_bgp_outbound_pe'}
        cmd_vr= f"neighbor {self.tb_params['ecva-wan2']} remote-as 100"
        self.bgp_config_vr = ['router bgp 200',cmd_vr]
        self.expected_adv_route_result=f"0.0.0.0          {self.tb_params['ecva-wan2']}"


    def test_VXOA_65670_TE_1017_validate_default_route_is_not_advertised_on_bgp_peer_when_down(self):
        self.step.genStep("Remove stale config")
        self.remove_stale_config()
        self.step.genStep("Configure BGP on the appliance")
        self.configbgp(self.sp1, **self.appliance_config)
        time.sleep(20)
        self.ConfigBGPNeighbour(self.sp1,**self.bgp_config_appliance)
        time.sleep(30)
        self.step.genStep("Configure BGP on the VR")
        self.ConfigVR(self.bgp_config_vr,self.vr2_sess[0])
        self.ValidateBGPStatus(self.tb_params['VR2-G1'])
        self.step.genStep(("Add Default Route 0.0.0.0/0 and eth1 as nexthop in appliance ECVA"))
        self.route_cmds=f"subnet 0.0.0.0/0 nexthop {self.tb_params['wanem-eth1']} interface wan0 metric 50"
        self.spsession['autovrf4-ecva'].execute(self.route_cmds)
        time.sleep(80)
        self.step.genStep("Verify if route is displayed on the VR")
        self.vr2_sess = createSpecificVRInfo('VR2')
        route_adv_status=self.vr2_sess[0]['vr_sess'].execute('sh ip bgp')
        assert_true(self.expected_adv_route_result in route_adv_status ,"Default Route is not Advertised")

        self.step.genStep("Bring Down the eth1 interface")
        self.wanem_sess=createWanemCliSession()
        self.wanem_sess.execute('ifconfig eth1 down')
        time.sleep(80)
        arp_status=self.spsession['autovrf4-ecva'].execute('sh arp')
        pat=r'wan0\s+(\S+)'
        match=re.search(pat,arp_status)
        assert_true(match.group(1)=='FAILED',"Interface wan0 is not down even after bringing it down from wanem")

        self.step.genStep("Validate that the default route is not advertised on the VR")
        route_adv_status = self.vr2_sess[0]['vr_sess'].execute('sh ip bgp')
        assert_true(self.expected_adv_route_result not in route_adv_status, "Default Route is not removed")

    def tearDown(self):
        try:
            self.step.genStep("Bring the eth1 interface up")
            self.wanem_sess = createWanemCliSession()
            self.wanem_sess.execute('ifconfig eth1 up')

            self.step.genStep("Remove the default route from the appliance")
            del_route=f"no subnet 0.0.0.0/0 nexthop {self.tb_params['wanem-eth1']} interface wan0"
            self.spsession['autovrf4-ecva'].execute(del_route)

            self.step.genStep("Remove BGP Session from VR")
            self.vr2_sess = createSpecificVRInfo('VR2')
            self.clear_bgp(self.vr2_sess[0])

            self.step.genStep("Remove BGP from the appliance")
            self.DeleteBGPNeighbor(self.sp1,self.tb_params['VR2-G1'])
            self.DisableBGP(self.sp1)
        except Exception as e:
            self.step.genStep(e)

    def remove_stale_config(self):
        self.step.genStep("Remove BGP Session from VR")
        self.vr2_sess = createSpecificVRInfo('VR2')
        self.clear_bgp(self.vr2_sess[0])

        self.step.genStep("Remove BGP from the appliance")
        self.DeleteBGPNeighbor(self.sp1, self.tb_params['VR2-G1'])
        self.DisableBGP(self.sp1)