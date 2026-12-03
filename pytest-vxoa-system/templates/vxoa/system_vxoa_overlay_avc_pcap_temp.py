import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

class SystemVxoaOverlaysAVCPcap(FlowsHelpers,unittest.TestCase):
    """
    Steps of this template:
    1. Copy the pcap file to tga
    2. Add a new ACL(rule) on both appliances.
    3. Add a new overlay with option 'Use ACL to Match Traffic' and apply it to appliances.
    4. Verify 1 overlay and 1 underlay tunnel are created and up - active
    5. Send matched traffic on tga.( tcpreplay -i eth1 --mbps 1 --loop 100000 XXX.pcap)
    5. Verify traffic is transmitted via overlay tunnel.
    6. Check flows details information and also the application in the flows details.
.
    Bridge mode
    author: xkong
    """
    def init(self):
        self.app_name = None
        self.pcap = None

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0] # Traffic Generator A
        self.tgb = self.tgs[1] # Traffic Generator B
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.pcap_resource_path = "resources/pcaps/"
        self.pcap_path = '/home/avc_pcap'
        self.init()

    def systemVxoaOverlaysAVCPcap(self):
        # Copy the pcap file from the local to tga
        self.__copyPcapFileToTga()
        # Setup overlays
        self.__overlaysSetupAndApply()
        # Replay the packets: tcpreplay
        self.__verifyTraffic()

    def __overlaysSetupAndApply(self):
        deleteTunnel(self.spsessions)
        self.acl = genRandomChar("alphabet", 8)
        self.step.genStep("Create new ACL '%s' with Application set as '%s'." % (self.acl, self.app_name))
        for spsession in self.spsessions:
            spsession.execute("access-list %s 10 permit app %s" % (self.acl, self.app_name))

        ol = genRandomChar("alphabet", 8)
        self.overlay_name=ol
        self.step.genStep("Add a new overlay '%s' with traffic access policy(acl) set as '%s' and apply it to appliances." % (ol, self.acl))
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, 'match': {'acl': self.acl}, "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                "backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)


        priority_test=0
        if compareApplianceVersion(self.spsessions[0],"8.2.0"):
            priority_test=20001
        else:
            priority_test=20000

        self.step.genStep("Verify route policies with priority %s are applied by overlay."%(priority_test))
        for spsession in self.spsessions:
            result = spsession.execute("show route-map map1 %s"%(priority_test))
            assert_true(self.acl in result)
            assert_true('%s overlay' % ol in result)

    def __copyPcapFileToTga(self):
        # On server tg, set up apache server and use the ssl configuration
        # Ssl certificates are well-prepared under directory "/home/ssl_test" on server tg

        self.tga['tgsess'].execute("mkdir %s" % self.pcap_path)
        # doScp(user, password, host, path, files, to_local=False)
        file = self.pcap_resource_path + self.pcap
        self.step.genStep('Copy the pcap from %s  to tga %s.' % (file,self.pcap_path))
        doScp(self.tga['login'], self.tga['password'], self.tga['mgmt_addr'], self.pcap_path, [file])


    def __verifyTraffic(self):
        self.step.genStep('After the 8.1.9 version,there are two ports with 0 traffic.')
        i=0
        if compareApplianceVersion(self.spsessions[0],'8.1.9'):
            i=2
        if compareApplianceVersion(self.spsessions[0], '9.2.0'):
            i = 0

        self.step.genStep('Replay the packets to send traffic with pcap[%s].' % (self.pcap))

        cmd = 'tcpreplay -i eth1 --mbps 1 --loop 100000 %s > /dev/null &' % self.pcap
        # the pcap file in folder 'AVCPcap'
        self.step.genInfo(self.tga['tgsess'].execute('cd %s' % self.pcap_path))
        self.step.genInfo(self.tga['tgsess'].execute(cmd))
        time.sleep(1)
        assert_true(self.verifyFlowsCount(expected=(i+1),loops=15,ports=['0']))

        self.step.genStep('Check the appliance name: %s' % self.app_name)
        self.__verifyAppNameInFlowDetails()

        self.step.genStep("Verify flow uses the configuration of new overlay - route map priority is '20000'.")
        if compareApplianceVersion(self.spsessions[0],'8.1.9'):
            self.app_name=(lab_credentials.get('ip_1089'))
            flowDetailRest = self.getFlowDetailRest(col=9, val=self.app_name)
        else:
            flowDetailRest = self.getFlowDetailRest(col=3, val=self.app_name)


        if compareApplianceVersion(self.spsessions[0],'8.2.0'):
            if 'Priority in Map (ACL)' in list(flowDetailRest['General']['Route'].keys()):
                priority = flowDetailRest['General']['Route']['Priority in Map (ACL)']
                if priority:
                    assert_equal('20001 (ACL: 10)', priority, "Current priority: %s." % priority)
            else:
                priority = flowDetailRest['General']['Route']['Priority in Map']
                if priority:
                    assert_equal('20001', priority, "Current priority: %s." % priority)
        else:
            if 'Priority in Map (ACL)' in list(flowDetailRest['General']['Route'].keys()):
                priority = flowDetailRest['General']['Route']['Priority in Map (ACL)']
                if priority:
                    assert_equal('20000 (ACL: 10)', priority, "Current priority: %s." % priority)
            else:
                priority = flowDetailRest['General']['Route']['Priority in Map']
                if priority:
                    assert_equal('20000', priority, "Current priority: %s." % priority)



        self.step.genStep("Abort the traffic and ensure the flows are cleared.")
        self.__abortSendTrafficsByTcpreplay(self.tgs[0])
        time.sleep(5)
        assert_true(self.verifyFlowsCount(expected=i, loops=15,ports=['0']))

    def __verifyAppNameInFlowDetails(self):
        # Get flows for specified columns, please see below col_name(col_num)
        # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27),
        actual_flow =[]
        self.overlay_name = (lab_credentials.get('ip_1089'))
        flow_test= applianceGet(RestURL.FLOWS)['flows']
        for flow_son_1 in flow_test:
            for flow_son_2 in flow_son_1:
                if flow_son_2==self.overlay_name:
                    actual_flow=flow_son_1
        #flow = self.getFlows([3])
        self.step.genInfo('Flow table: %s' % actual_flow)
        expect_flow = self.app_name
        self.step.genInfo("Actual appliance: %s. Expected appliance: %s" % (actual_flow[3].lower(),expect_flow))
        assert_equal(actual_flow[3].lower(), expect_flow)

    def __abortSendTrafficsByTcpreplay(self,tg_infos):
        """
        Send commnad "killall tcpreplay" to abort the traffics generated by iperf.
        """
        self.tga['tgsess'].execute("killall -9 tcpreplay")
        self.step.genInfo('Waiting for 20 seconds')
        time.sleep(20)

    def tearDown(self):
        try:
            self.__abortSendTrafficsByTcpreplay(self.tgs[0])
            self.step.genStep('Delete the pcap from TGA')
            self.tga['tgsess'].execute( "rm -rf %s" % self.pcap_path)
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.step.genStep("Restore tunnel on appliances.")
            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.execute("no access-list %s" % self.acl), self.spsessions))
            list(map(lambda x: x.execute('write memory'), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
