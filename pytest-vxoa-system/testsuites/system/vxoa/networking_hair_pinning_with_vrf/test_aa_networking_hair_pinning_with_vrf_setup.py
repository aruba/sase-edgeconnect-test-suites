import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.networking_hair_pinning_with_vrf,
    pytest.mark.test_aa_networking_hair_pinning_with_vrf_setup
]
class TestAaNetworkingHairPinningWithVrfSetup(SystemVxoaHairPinningWithVrfTemp, SystemVxoaHairPinningTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-59721 : test_aa_networking_hair_pinning_with_vrf_setup
    1. Prepare the setup for the Hairpinning with vrf tests
    2. Enable vrf and add segments, Add and Assign regions,
    3. Configure appliance as Hub and Create Overlay's
    4. Add Route in TG's 
    5. Enable Internal-hairpin on Hub applaiance
    author: bharath.g-m
    """

    def init(self):
        # VXs
        self.sp_name = ['autovrfhp-ecva', 'autovrfhp-ecvb', 'autovrfhp-ecvc' , 'autovrfhp-ecvd']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['autovrfhp-tga1', 'autovrfhp-tgb1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # vxa wan0
        self.spa_wan0 = self.tb_para['ecva-wan0-ip']
        # vxa lan0
        self.spa_lan0 = self.tb_para['ecva-lan0-ip']
        # vxa wan0
        self.spb_wan0 = self.tb_para['ecvb-wan0-ip']
        # vxa lan0
        self.spb_lan0 = self.tb_para['ecvb-lan0-ip']
        # vxc wan0
        self.spc_wan0 = self.tb_para['ecvc-wan0-ip']
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['to_autovrfhp-ecvb_hairpin_vrf', 'to_autovrfhp-ecva_hairpin_vrf', 'None']

    def test_aa_networking_hair_pinning_with_vrf_setup(self):
        self.confgiHairPin(self.spsessions[2], 'enable')
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.enableRegionalRouting()
        self.unassignRegions()
        self.removeRegions()
        self.addRegions()
        self.assignRegions()
        json_data={
          "id": "%s" % self.hub_nepk,
          "networkRole": 1,
          "site": "",
          "sitePriority": 0
        }
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.hub_nepk, json_data)
        json_data = {
            "id": "%s" % self.hub2_nepk,
            "networkRole": 1,
            "site": "",
            "sitePriority": 0
        }
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.hub2_nepk, json_data)
        #
        self.enable_vrf()
        #
        self.add_segments(segments=self.all_segments)
        #

        self.enableSubnetSharing_vrf(self.sps)
        # enable hair-pin on hub
        self.confgiHairPin(self.spsessions[2], 'enable')
        # Create Overlay
        self.configOverlay()
        self.step.genStep("add route in tga to tgb")
        try:
            self.traffic_sess = self.tgs[0]['tgsess']
            self.traffic_sess.execute(
                "ip route add %s/32 via %s" % (
                    self.tgs[1]['datapath_ip'], self.spa_lan0))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        self.step.genStep("add route in tgb to tga")
        try:
            self.traffic_sess = self.tgs[1]['tgsess']
            self.traffic_sess.execute(
                "ip route add %s/32 via %s" % (
                    self.tgs[0]['datapath_ip'], self.spb_lan0))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        # erase network memory
        self.systemNetworkMemoryErase()