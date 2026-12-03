import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysBlackout
]
class TestOverlaysBlackout(FlowsHelpers, TestCase):
    """
    vxoa-3180:Verify flow switches to the correct tunnel in Blackout mode.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.tgs = createAllTgInfos()
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
    
    def __getTunnelTraffic(self, tunnel):
        result = self.spsessions[0].execute("show tunnel %s" % tunnel)
        traffic = int(re.findall(r'LAN Rx Bytes.*?(\d+)', result)[0])
        return traffic
    
    def __verifyTunnelTraffic(self, primary_state):
        self.step.genStep("Verify traffic is transmitted via %s." % (self.primary_udl_tunnel if primary_state else self.backup_udl_tunnel))
        self.step.genInfo("Get original traffic of underlay tunnels.")
        orig_pri_traffic = self.__getTunnelTraffic(self.primary_udl_tunnel)
        orig_bak_traffic = self.__getTunnelTraffic(self.backup_udl_tunnel)
        self.step.genInfo("Wait for 1 minute.")
        time.sleep(60)
        self.step.genInfo("Get final traffic of underlay tunnels.")
        fin_pri_traffic = self.__getTunnelTraffic(self.primary_udl_tunnel)
        fin_bak_traffic = self.__getTunnelTraffic(self.backup_udl_tunnel)
        assert_equal(fin_pri_traffic - orig_pri_traffic > 0, primary_state)
        assert_equal(fin_bak_traffic - orig_bak_traffic > 0, not primary_state)

    def _enableLocalSubnet(self):
        # Enable subnet sharing for optimized-flows
        self.step.genStep("Enable subnet sharing for appliances")
        self.spsessions[0].execute("system auto-subnet add-local-lan  enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan  enable")
        self.spsessions[1].execute("system auto-subnet add-local-lan  enable")
        self.spsessions[1].execute("system auto-subnet add-local-wan  enable")

    def test_OverlaysBlackout(self):
        deleteTunnel(self.spsessions)
        self._enableLocalSubnet()
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Blackout mode on and apply it to appliances." % ol)
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, "useBackupOnBrownout": False,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],"backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        
        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        hostname = self.sps[1]['name'].upper()
        ol_tunnel = "to_%s_%s" % (hostname, ol)
        self.primary_udl_tunnel = "to_%s_%s-%s" % (hostname, self.drive_data['wan_labels'][0], self.drive_data['wan_labels'][0])
        self.backup_udl_tunnel = "to_%s_%s-%s" % (hostname, self.drive_data['wan_labels'][1], self.drive_data['wan_labels'][1])
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genInfo("Verify primary underlay tunnel %s exists." % self.primary_udl_tunnel)
        self.step.genInfo("Verify backup underlay tunnel %s exists." % self.backup_udl_tunnel)
        result = self.spsessions[0].execute("show tunnel %s" % ol_tunnel)
        assert_true(self.primary_udl_tunnel in result and self.backup_udl_tunnel in result)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)
        self.spsessions[0].execute('active-flows reset-all')
        self.spsessions[1].execute('active-flows reset-all')
        self.step.genStep("Send matched traffic from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port)
        time.sleep(5)
        assert_true(self.verifyFlowsCount(expected=1,ports=self.port))
        
        self.step.genStep("Verify traffic is transmitted via primary underlay tunnel.")
        self.__verifyTunnelTraffic(True)
        
        self.step.genStep("Bring down the interface eth1 which is linked to the primary underlay tunnel on wanem.")
        self.wanemsession.execute("ifdown eth1")
        self.step.genStep("Wait for 3 minutes.")
        time.sleep(180)
        
        self.step.genStep("Verify traffic is transmitted via backup underlay tunnel.")
        self.__verifyTunnelTraffic(False)
        
        self.step.genStep("Resume the interface eth1 on wanem.")
        self.wanemsession.execute("ifup eth1")
        self.step.genStep("Wait for 5 minutes.")
        time.sleep(300)
        
        self.step.genStep("Verify traffic goes back to the primary underlay tunnel again.")
        self.__verifyTunnelTraffic(True)
        
    def tearDown(self):
        try:
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: x.close(), self.spsessions))
            self.wanemsession.execute("ifup eth1")
            closeWanemCliSession(self.wanemsession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
