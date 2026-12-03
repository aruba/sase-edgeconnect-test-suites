import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_brownout_blackout,
    pytest.mark.datapath_brownout_blackout,
    pytest.mark.datapath_brownout_blackout_mini,
    pytest.mark.test_tunnel_state_not_marked_down_brownout
]
class TestTunnelStateNotMarkedDownBrownout(SystemVxoaBrownoutBlackoutTemp,TestCase):
    """
    VXOA-48303:Verify Tunnel State is not Marked Brownout when Introduce 100% Loss
    author: Roxanne
    """

    def init(self):
        self.overlay_name = "one_underlay_link"
        self.delay_jitter_loss = "0 0 100"
        self.mode = self.drive_data['mode'][0]
        self.tunnel_name = ["a2b", "b2a"]

    def test_tunnel_state_not_marked_down_brownout(self):
        self.__createIPSecTunnels()
        assert_true(self.__verifyTunnelStatus(self.drive_data['status'][0]))
        self.configureDelayJitterLossOnWanem()
        #self.tunnel_id = self.getTunnelID(self.tunnel_name[0])
        #self.verifyDelayJitterLossIntroduced()
        assert_true(self.__verifyTunnelStatus(self.drive_data['status'][1]))

    def __createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        time.sleep(10)
        self.step.genStep('Use CLI to create a new %s tunnel between appliances.' % self.mode)
        for i,sess in enumerate(self.spsessions):
            local_ip = self.tga['app_ip'].strip() if i == 0 else self.tgb['app_ip'].strip()
            remote_ip = self.tgb['app_ip'].strip() if i == 0 else self.tga['app_ip'].strip()
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (self.tunnel_name[i], local_ip, remote_ip))
            sess.execute("interface tunnel %s ipsec preshared-key 12345678" % self.tunnel_name[i])
            sess.execute("interface tunnel %s ipsec enable" % self.tunnel_name[i])
            sess.execute("interface tunnel %s admin up" % self.tunnel_name[i])

    def __verifyTunnelStatus(self, status):
        for i in range(10):
            self.step.genStep('Verify status is changed to "%s".' % status)
            response = getTunnelInfo(self.spsessions[0])
            if response['Oper'] == status:
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10)
        return False

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            deleteTunnel(self.spsessions)
            rmWanemDelay(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[0])
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
