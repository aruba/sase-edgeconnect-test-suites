from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

class SystemVxoaOverlaysDownAction(FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Add a new overlay with Overlay Down Action set and apply it to appliances.
    2. Verify 1 overlay and 1 underlay tunnel are created and up - active.
    3. Verify route policy created by overlay, its Fallback value should be the down action set.
    4. Send matched traffic from tga to tgb.
    5. Verify traffic is transmitted via overlay tunnel.
    
    Test #1:
    6. Bring down the interface eth1 which is linked to the primary underlay tunnel on wanem.
    7. Verify traffic takes the down action.
    8. Resume the interface eth1 on wanem.
    9. Verify traffic goes back to the overlay tunnel.
    
    Test #2:
    6. Disable subnet sharing on both appliances.
    7. Verify traffic takes the down action.
    8. Enable subnet sharing on both appliances.
    9. Verify traffic goes back to the overlay tunnel.
    author: yizhang
    """
    def init(self):
        self.exp_down_atction = None
        self.test = None
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.beyond815 = compareApplianceVersion(self.spsessions[0], "8.1.5")
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond820 = compareApplianceVersion(self.spsessions[0], "8.2.0")

        self.init()
    
    def __getTunnelTraffic(self, tunnel):
        result = self.spsessions[0].execute("show tunnel %s" % tunnel)
        traffic = int(re.findall(r'LAN Rx Bytes.*?(\d+)', result)[0])
        return traffic

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)
        
    def systemVxoaOverlaysDownAction(self):
        deleteTunnel(self.spsessions)
        down_action = {'pass-through': 1, 'pass-through-unshaped': 2, 'drop': 3}
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Down Action set as '%s' and apply it to appliances." % (ol, self.exp_down_action))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, 'overlayFallbackOption': down_action[self.exp_down_action],
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],"backup": []}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        
        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

        self.step.genStep("Enable option 'Automatically include local subnets'.")
        #map(lambda x: x.execute("system auto-subnet add-local enable"), self.spsessions)
        self.__enableLocalSubnets('enable')

        priority=0
        if compareApplianceVersion(self.spsessions[0], "8.2.0"):
            priority=20001
        else:
            priority=20000

        self.step.genStep("Verify route policies with priority %s, Fallback value set as '%s' are applied by overlay." % (priority,self.exp_down_action))
        for spsession in self.spsessions:
            result = spsession.execute("show route-map map1 %s"%(priority))
            assert_true('%s overlay' % ol in result)
            act_down_action = re.findall(r'Down Action:\s+(\S+)', result)[0]
            assert_equal(act_down_action, self.exp_down_action)
        
        self.step.genStep("Send matched traffic from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port)
        time.sleep(5)
        assert_true(self.verifyFlowsCount(expected=1,ports=self.port))

        self.step.genStep("Get overlay tunnel and primary underlay tunnel id.")
        hostname = self.sps[1]['name'].upper()
        ol_tunnel = "to_%s_%s" % (hostname, ol)
        pri_udl_tunnel = "to_%s_%s-%s" % (hostname, self.drive_data['wan_labels'][0], self.drive_data['wan_labels'][0])
        result = self.spsessions[0].execute("show tunnel %s" % ol_tunnel)
        ol_tunnel_id = re.findall(r'%s\((.*?)\)' % ol_tunnel, result)[0]
        pri_udl_tunnel_id = re.findall(r'%s\((.*?)\)' % pri_udl_tunnel, result)[0]
        self.step.genStep("Verify traffic is transmitted via overlay tunnel.")

        sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        if self.beyond815:
            assert_true(self.flows[0][3] == ol_tunnel or self.flows[0][3] == pri_udl_tunnel)
        else:
            assert_true(self.flows[0][3] == ol_tunnel_id or self.flows[0][3] == pri_udl_tunnel_id)

        if self.test == 1:
            self.step.genStep("Admin down overlay tunnel(primary underlay tunnel).")
            self.spsessions[0].execute("interface tunnel %s admin down" % pri_udl_tunnel_id)
            self.step.genStep("Wait for 3 mins.")
            time.sleep(180)
        else:
            self.step.genStep("Disable 'Automatically include local subnets' option.")
            #map(lambda x: x.execute("system auto-subnet disable"), self.spsessions)
            self.__enableLocalSubnets('disable')
            # Because packet will continue its old route, so need to disconnect and start again
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            time.sleep(5)
            sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port)
            self.step.genStep("Wait for 10 secs.")
            time.sleep(10)

        if compareApplianceVersion(self.spsessions[0],'8.2.1'):
            self.fallback_tunnel = 'Policy Drop' if self.exp_down_action == 'drop' else 'Passthrough'
        elif (self.beyond817):
            self.fallback_tunnel = 'Policy Drop' if self.exp_down_action == 'drop' else 'pass-through'
        else:
            self.fallback_tunnel = 'Policy Drop' if self.exp_down_action == 'drop' else self.exp_down_action
        self.step.genStep("Verify traffic takes the down action %s." % self.fallback_tunnel)
        assert_true(self.verifyFlowsCount(expected=1,ports=self.port))
        self.step.genStep("Flows: %s" % self.flows)
        assert_true(self.fallback_tunnel in self.flows[0][3])

        if self.test == 1:
            self.step.genStep("Admin up overlay tunnel(primary underlay tunnel) again.")
            self.spsessions[0].execute("interface tunnel %s admin up" % pri_udl_tunnel_id)
            self.step.genStep("Wait for 3 mins.")
            time.sleep(180)
        else:
            self.step.genStep("Enable option 'Automatically include local subnets'.")
            #map(lambda x: x.execute("system auto-subnet enable"), self.spsessions)
            self.__enableLocalSubnets('enable')

            # Because packet will continue its old route, so need to disconnect and start again
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            self.spsessions[0].execute('active-flows reset-all')
            time.sleep(5)
            sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port)
            self.step.genStep("Wait for 10 secs.")
            time.sleep(30)

        self.step.genStep("Verify traffic goes back to the primary underlay tunnel.")
        assert_true(self.verifyFlowsCount(expected=1,ports=self.port))
        self.step.genStep("Flows: %s" % self.flows)
        if self.beyond815:
            assert_true(self.flows[0][3] == ol_tunnel or self.flows[0][3] == pri_udl_tunnel)
        else:
            assert_true(self.flows[0][3] == ol_tunnel_id or self.flows[0][3] == pri_udl_tunnel_id)
        
    def tearDown(self):
        try:
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            self.__enableLocalSubnets('enable')
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: x.execute("system auto-subnet enable"), self.spsessions))
            self.step.genStep("Enable option 'Automatically include local subnets' as test_aa_overlays_setup.py to avoid affect other cases")
            #map(lambda x: x.execute("system auto-subnet add-local disable"), self.spsessions)
            self.__enableLocalSubnets('enable')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
