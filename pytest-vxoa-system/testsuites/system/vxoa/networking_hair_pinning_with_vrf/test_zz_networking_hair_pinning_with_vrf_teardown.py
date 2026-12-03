import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.networking_hair_pinning_with_vrf,
    pytest.mark.test_zz_networking_hair_pinning_with_vrf_teardown
]
class TestZzNetworkingHairPinningWithVrfTeardown(SystemVxoaHairPinningWithVrfTemp, SystemVxoaHairPinningTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-59733 : test_zz_networking_hair_pinning_with_vrf_teardown
    1. Unconfigure DNAT rules of segments
    2. Configure int-hairpin which is default on Hub
    3. Remove applied overlay and Overlay config
    4. Remove Regions
    5. Remove vrf
    6. Remove routes configs on TG's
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
        self.tgs_name = ['autovrfhp-tga1', 'autovrfhp-tgb1', 'autovrfhp-tgc2']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

    def test_zz_networking_hair_pinning_with_vrf_teardown(self):
        self.confgiHairPin(self.spsessions[2], 'enable')
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.unassignRegions()
        self.removeRegions()
        #
        self.delete_segments()
        self.disable_vrf()
        #
        self.step.genStep("del route in tga to tgb")
        try:
            self.traffic_sess = self.tgs[0]['tgsess']
            self.traffic_sess.execute(
                "ip route del %s/32 via %s" % (
                    self.tgs[1]['datapath_ip'], self.spa_lan0))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        self.step.genStep("del route in tgb to tga")
        try:
            self.traffic_sess = self.tgs[1]['tgsess']
            self.traffic_sess.execute(
                "ip route del %s/32 via %s" % (
                    self.tgs[0]['datapath_ip'], self.spb_lan0))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        # erase network memory
        self.systemNetworkMemoryErase()
    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)