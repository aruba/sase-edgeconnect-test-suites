import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_089_source_protocol_sdwan_bgp_set_permit
]
class Test_TC_089_Source_Protocol_SDWAN_BGP_Set_Permit(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (BGP);
    TC-089: Match: Source Protocol:SD-WAN(BGP); Set: Permit;
            Verify all remotely learned bgp routes are advertised to local bgp peer.
    author: jhuang
    """
    def init(self):
        # Initialize settings
        self.init_subnet_sharing = 1
        self.init_bgp = 1
        self.init_ospf = 1
        self.init_tunnel = 1
        self.init_teardown = 0
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-bgp"},
                    "set": {"action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-bgp"},
                    "set": {"action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for two bgp peers on %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_103_out outbound' % self.vr3_g1)
        time.sleep(30)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify all remotely learned bgp routes are advertised to local bgp peer.")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        vr2_connected = self.vrs[0]['vr_sess'].execute('sh ip route connected | tee /append -')
        self.step.genInfo("vr2_connected: %s" % vr2_connected)
        for subnet in sp_adv_to_vr2:
            sub_prefix = str(subnet).split('/')[0]
            assert_true(sub_prefix in vr2_learned or sub_prefix in vr2_connected)
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        vr3_connected = self.vrs[1]['vr_sess'].execute('sh ip route connected | tee /append -')
        self.step.genInfo("vr3_connected: %s" % vr3_connected)
        for subnet in sp_adv_to_vr3:
            sub_prefix = str(subnet).split('/')[0]
            assert_true(sub_prefix in vr3_learned or sub_prefix in vr3_connected)

    def test_TC_089_Source_Protocol_SDWAN_BGP_Set_Permit(self):
        self.systemVxoaRouteFilterTemp()
