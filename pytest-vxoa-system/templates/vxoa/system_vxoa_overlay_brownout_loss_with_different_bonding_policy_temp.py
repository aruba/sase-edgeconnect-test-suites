from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

class SystemVxoaOverlaysBrownoutLossWithDifferentBondingPolicy(FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Add a new overlay with following settings and apply it to appliances.
       - Enable brownout mode
       - Set brownout loss to 1
       - Set bonding policy
    2. Verify 1 overlay and 2 underlay tunnels are created and up - active.
    3. Send matched traffic from tga to tgb.
    4. Verify traffic is transmitted via primary underlay tunnel.
    5. Configure loss to a proper value for eth1 on wanem.
    6. Wait for 3 mins.
    7. Verify traffic is transmitted via backup underlay tunnel.
    8. Restore loss to 0 on wanem.
    9. Verify traffic goes back to the primary underlay tunnel again.
    author: yizhang
    """
    def init(self):
        self.bonding_policy = None
        self.loss_thres = None
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.tgs = createAllTgInfos()
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        # Force an immediate rotation of the log files
        self.spsessions[0].execute("logging files rotation force")
        self.init()
    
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
        pri_amount = fin_pri_traffic - orig_pri_traffic
        bak_amount = fin_bak_traffic - orig_bak_traffic
        self.step.genInfo("Traffic amount for primary underlay tunnel: %s." % pri_amount)
        self.step.genInfo("Traffic amount for backup underlay tunnel: %s." % bak_amount)
        if primary_state:
            assert_true(pri_amount > 0 and bak_amount == 0)
        else:
            assert_true(pri_amount < bak_amount)
        
    def systemVxoaOverlaysBrownoutLossWithDifferentBondingPolicy(self):
        """
        Latest response from Lokesh:
        So when we add browout loss threshold, our FEC engine has the capability to correct some loss and that's the reason why
        You don't see it go to backup because we are able to correct some loss and be below the given threshold limit.

        If you need to automate this use case then increase the threshold to a higher value.

        PS - For High availability mode where we do 1:1 fec, we can correct a very high loss (approx 30%), for rest of the modes the
        Correction value is not that high.

        Thanks,
        -Lokesh
        """
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Brownout mode on, loss threshold set as 1 , bonding policy set as %s and apply it to appliances." % (ol, bonding_policy_map[str(self.bonding_policy)]))
        self.gmsrest.renameInterfaceLabels()
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, "useBackupOnBrownout": True, 'brownoutThresholds': {'loss': 1.0, 'jitter': 0, 'latency': 0},
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]], "backup": [wan_labels[self.drive_data['wan_labels'][1]]]}, "bondingPolicy": int(self.bonding_policy)}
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
        
        self.step.genStep("Send matched traffic from tga to tgb.")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.port, protocol='udp')
        time.sleep(5)
        assert_true(self.verifyFlowsCount(expected=1, ports=self.port))
        
        self.step.genStep("Verify traffic is transmitted via primary underlay tunnel.")
        self.__verifyTunnelTraffic(True)
        
        self.step.genStep("Configure loss to %s for eth1 on wanem." % self.loss_thres)
        cfgWanDelayLoss(self.wanemsession, "4000 4000 0 %s" % self.loss_thres, "4000 4000 0 0")
        self.step.genStep("Wait for 3 mins.")
        time.sleep(180)
        
        self.step.genStep("Verify traffic is transmitted via backup underlay tunnel.")
        self.__verifyTunnelTraffic(False)
        
        self.step.genStep("Restore loss to 0 on wanem.")
        cfgWanDelayLoss(self.wanemsession, "4000 4000 0 0", "4000 4000 0 0")
        self.step.genStep("Wait for 6 mins.")
        time.sleep(360)
        
        self.step.genStep("Verify traffic goes back to the primary underlay tunnel again.")
        self.__verifyTunnelTraffic(True)
        
        self.step.genStep("Check /var/log/messages on appliance, verify there aren't any sysd & tunneld errors.")
        response = self.spsessions[0].execute("show log matching 'sysd.ERR|tunneld.ERR'").splitlines()
        response = [x for x in response if "show log matching" not in x and x != '']
        assert_false(response)
        
    def tearDown(self):
        try:
            rmWanemDelay(self.wanemsession)
            closeWanemCliSession(self.wanemsession)
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
