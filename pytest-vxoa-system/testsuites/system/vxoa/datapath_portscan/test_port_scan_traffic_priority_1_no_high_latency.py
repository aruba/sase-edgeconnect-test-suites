import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.test_port_scan_traffic_priority_1_no_high_latency
]
class TestPortScanPriority1NoHighLatency(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46639:Run tunnel traffic with priority 1, start scanner traffic, verify tunnel traffic does not see high latency
    author:zdai
    """

    def init(self):
        self.overlay_name = "show_queue"
        self.beyond8191 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0356')))

    def systemVxoaPortScanTemp(self):
        self.step.genStep("Delete all route policies and tunnels")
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

    def test_port_scan_traffic_priority_1_no_high_latency(self):
        self.systemVxoaPortScanTemp()

    def verifyDelayJitterLossIntroduced(self, spsession, tunnel_id):
        flag = False
        for i in range(5):
            if self.beyond8191:
            # if ("8.1.9" in self.getCurrentVersion(spsession)):
                if flag == verifyDelayJitterLossByTunbug819(spsession, tunnel_id, self.delay_jitter_loss):
                    time.sleep(10)
                else:
                    flag = True
                    break
            else:
                if flag == verifyDelayJitterLossByTunbug(spsession, tunnel_id, self.delay_jitter_loss):
                    time.sleep(10)
                else:
                    flag = True
                    break
        assert_true(flag)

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
