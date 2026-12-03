import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.test_port_scan_port_scan_priority_1_no_loss
]
class TestPortScanPriority1NoLoss(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46638:Run tunnel traffic with priority 1, start scanner traffic, verify tunnel traffic does not see any loss.
    author:zdai
    """

    def init(self):
        self.overlay_name = "show_queue"

    def systemVxoaPortScanTemp(self):
        self.step.genStep("Delete all qos policies and tunnels")
        deleteQoSPolicies(self.spsessions[0])
        deleteQoSPolicies(self.spsessions[1])
        deleteTunnel(self.spsessions)
        self.createTunnels()
        self.step.genInfo("tunnelNameList:%s" % self.tunnel_names)
        self.configQosPolicy()
        self.spsessions[0].execute("show qos-map map1")
        self.sendNmapTraffic()
        tunnelID = self.getTunnelID(self.tunnel_names[0])
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID)
        tunnelID = self.getTunnelID(self.tunnel_names[1])
        self.verifyDelayJitterLossIntroduced(self.spsessions[1], tunnelID)

    def test_port_scan_traffic_priority_1_no_loss(self):
        self.systemVxoaPortScanTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            self.abortSendTraffics()
            deleteQoSPolicies(self.spsessions[0])
            deleteQoSPolicies(self.spsessions[1])
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
