import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.test_samevrf_ebgp_code_coverage,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase1
]
class test_samevrf_ebgp_code_coverage(SystemVxoaBGPvrf, TestCase):
    """
    VXOA-62239: Testcase for configure BGP and verify BGP policies, BGP route maps, RTM Redistribution Information, etc
    Author: mchavda
    Testplan/Testcase numbers: Code_Coverage.xlsx/
    Test steps:
    1. Configure BGP between ecva-lan1 and VR1-G1
    2. configure BGP between ecvb-lan3 and VR8-G1
    3. Verify BGP status is up, BGP policies, BGP route maps, RTM Redistribution Information, BGP neighbor table,
       Routing summary, BGP acl table, routmap debug, redistribution routemap and rtmap-debug lookup-ss-map
    """
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_default2=self.drive_data['Bgp_default2']
        self.sp_ix_d=int(self.bgp_default[0])
        self.sp_ix_d2=int(self.bgp_default2[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.vr_ix_d2=int(self.bgp_default2[1])
        # self.bgp_config_default={'asn':'100','rtr_id':'<redacted-ip>'}
        # self.bgp_config_default2={'asn':'300','rtr_id':'<redacted-ip>'}
        self.bgp_config_default = {'asn': '100', 'rtr_id': self.drive_data['router_ids'][0]}
        self.bgp_config_default2 = {'asn': '300', 'rtr_id': self.drive_data['router_ids'][1]}
        self.bgp_config_default_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_default[3]]}
        self.bgp_config_default2_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_default2[3]]}
        self.bgp_config_default_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.bgp_config_default2_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 300'.format(self.tb_params[self.bgp_default2[2]]), 'exit', 'exit']
        a=self.drive_data['Bgp_default_learned_nw_appliance']
        b=self.drive_data['Bgp_default2_learned_nw_appliance']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_default2_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]

    def test_samevrf_ebgp_code_coverage(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_d2])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_d2])
        self.DisableBGP(self.sps[self.sp_ix_d2],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d2],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d2],'','Red')
        self.step.genStep("Configure BGP on Appliance")
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d],vrfname='Default',**self.bgp_config_default_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_default_vr,VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default[3]],appliance=self.spsessions[self.sp_ix_d],retry=20))


        out1 = self.allspsessions[0].execute("show bgp policies")
        assert_true("BGP Neighbor Policy Table:" in out1)
        out2 = self.allspsessions[0].execute("show bgp route-maps")
        assert_true("BGP Route Map Table:" in out2)
        out3 = self.allspsessions[0].execute("show rtm redist")
        assert_true("RTM Redistribution Information" in out3)
        out4 = self.allspsessions[0].execute("show bgp neighbors")
        assert_true("BGP Neighbor Table" in out4)
        #self.allspsessions[0].execute("bgp route-refresh <redacted-ip>")
        self.allspsessions[0].execute("bgp route-refresh %s" % self.tb_params['VR1-G1'])
        time.sleep(5)
        out5 = self.allspsessions[0].execute("show routing summary")
        assert_true("Total Active" in out5)
        self.allspsessions[0].execute("show bgp acl-table")
        self.allspsessions[0].execute("alarms unacknowledge 0")
        out6 = self.allspsessions[0].execute("show rtmap default_rtmap_to_subsh debug")
        assert_true("RTMAP default_rtmap_to_subsh" in out6)
        out7 = self.allspsessions[0].execute("show rtmap default_rtmap_to_subsh 65505 debug")
        assert_true("Redist rtmap default_rtmap_to_subsh Debug Information" in out7)
        out8 = self.allspsessions[0].execute("show redistribution route-maps")
        assert_true("Redistribution route maps debug Information" in out8)
        self.allspsessions[0].execute("rtmap-debug lookup-ss-map")

        self.step.genStep("Configure BGP on Appliance")
        self.configbgp(self.sps[self.sp_ix_d2],**self.bgp_config_default2)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d2],vrfname='Default',**self.bgp_config_default2_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_default2_vr,VR=self.vrs[self.vr_ix_d2])
        self.show_vr_config(self.vrs[self.vr_ix_d2])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default2[3]],appliance=self.spsessions[self.sp_ix_d2],retry=20))
        self.step.genStep("Validate route learning and redistribution in appliance")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,'Red',3,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',3,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learning in VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default2_sp))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_sp))

    def after(self):
        self.step.genStep("Clear configuration")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_d2])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_d2])
        self.DisableBGP(self.sps[self.sp_ix_d2],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d2],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d2],'','Red')


