from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import DhcpHelpers

class SystemVxoaOverlaysAVC(FlowsHelpers, DhcpHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Add a new ACL(rule) on both appliances.
    2. Add a new overlay with option 'Use ACL to Match Traffic' and apply it to appliances.
    3. Verify 1 overlay and 1 underlay tunnel are created and up - active..
    4. Send matched traffic from tga to tgb.(Start a tcp/udp perf session and set the port for the application under test)
    5. Verify traffic is transmitted via overlay tunnel.
    6. Check flows details information and also the application in the flows details.
.
    author: xkong
    """
    def init(self):
        self.app_name = None
        self.ports = None


    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.new_port_tcp_list = []
        self.new_port_udp_list = []
        #if compareApplianceVersion(self.spsessions[0],'8.1.7'):
         #   self.app_name=(self.app_name).capitalize()
        self.protocol = 'tcp'
        self.app_name_udp = None
        self.init()
        
    def systemVxoaOverlaysAVC(self):
        self.__parsePorts()
        self.__overlaysSetupAndApply()
        # send tcp flows
        if self.new_port_tcp_list != []:
            self.__verifyTraffic(self.new_port_tcp_list)
        # send udp flows
        if self.new_port_udp_list !=[]:
            self.protocol = 'udp'
            if self.app_name_udp!=None:
                self.app_name=self.app_name_udp
            self.__verifyTraffic(self.new_port_udp_list)


    def __overlaysSetupAndApply(self):
        self.acl = genRandomChar("alphabet", 8)
        self.step.genStep("Create new ACL '%s' with Application set as '%s'." % (self.acl, self.app_name))
        for spsession in self.spsessions:
            spsession.execute("access-list %s 10 permit app %s" % (self.acl, self.app_name))

        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)

        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with traffic access policy(acl) set as '%s' and apply it to appliances." % (ol, self.acl))
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, 'match': {'acl': self.acl}, "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                "backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 10 secs.")
        time.sleep(10)

        self.step.genStep("Verify route policies with priority 20000 or 20001 are applied by overlay.")
        for spsession in self.spsessions:
            result = spsession.execute("show route-map map1 20000")
            result_2=spsession.execute("show route-map map1 20001")

            if (self.acl in result_2):
                assert_true('%s overlay' % ol in result_2)
            elif (self.acl in result):
                assert_true('%s overlay' % ol in result)
            else:
                assert_true(False)



    def __verifyTraffic(self, portList):
        for port in portList:
            self.step.genStep('Send traffic from tga to tgb with protocol[%s] port[%s]-- application matched.' % (self.protocol, port))
            sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [port], self.protocol)
            time.sleep(5)
            sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
            if sp_version>=819:
                assert_true(self.verifyFlowsCount(expected=1, loops=5, ports=[str(port)]))
            elif sp_version==0:
                assert_true(self.verifyFlowsCount(expected=1, loops=5, ports=[str(port)]))
            #elif port=='443':
                #assert_true(self.verifyFlowsCount(expected=2, loops=5, ports=[str(port)]))
            else:
                assert_true(self.verifyFlowsCount(expected=1, loops=5, ports=[str(port)]))

            self.step.genStep('Check the appliance name: %s' % self.app_name)
            self.__verifyAppNameInFlowDetails([str(port)])

            if compareApplianceVersion(self.spsessions[0], "8.2.0"):
                self.step.genStep("Verify flow uses the configuration of new overlay - route map priority is '20001'.")
                flowDetailRest = self.getFlowDetailRest(col=3, val=self.app_name)
                if 'Priority in Map (ACL)' in list(flowDetailRest['General']['Route'].keys()):
                    priority = flowDetailRest['General']['Route']['Priority in Map (ACL)']
                    if priority:
                        assert_equal('20001 (ACL: 10)', priority, "Current priority: %s." % priority)
                else:
                    priority = flowDetailRest['General']['Route']['Priority in Map']
                    if priority == 'default':
                        assert_equal('default', priority, "Current priority: %s." % priority)
                    else:
                        assert_equal('20001', priority, "Current priority: %s." % priority)

            else:
                self.step.genStep("Verify flow uses the configuration of new overlay - route map priority is '20000'.")
                flowDetailRest = self.getFlowDetailRest(col=3, val=self.app_name)
                if 'Priority in Map (ACL)' in list(flowDetailRest['General']['Route'].keys()):
                    priority = flowDetailRest['General']['Route']['Priority in Map (ACL)']
                    if priority:
                        assert_equal('20000 (ACL: 10)', priority, "Current priority: %s." % priority)
                else:
                    priority = flowDetailRest['General']['Route']['Priority in Map']
                    if priority == 'default':
                        assert_equal('default', priority, "Current priority: %s." % priority)
                    else:
                        assert_equal('20000', priority, "Current priority: %s." % priority)
                pass


            self.step.genStep("Abort the traffic and ensure the flows are cleared.")
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.spsessions[0].execute("active-flows reset-all")
            sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
            if sp_version >= 819:
                assert_true(self.verifyFlowsCount(expected=0, loops=15, ports=[str(port)]))
            elif sp_version==0:
                assert_true(self.verifyFlowsCount(expected=0, loops=15, ports=[str(port)]))

            #elif port=='443':
                #assert_true(self.verifyFlowsCount(expected=1, loops=15, ports=[str(port)]))
            else:
                assert_true(self.verifyFlowsCount(expected=0, loops=15, ports=[str(port)]))





    def __verifyAppNameInFlowDetails(self, port):
        # Get flows for specified columns, please see below col_name(col_num)
        # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27),
        flow = self.getFlows([3,9,16,27], ports=port)
        self.step.genInfo('Flow table: %s' % flow)
        actual_flow = flow[0][0]
        expect_flow = self.app_name
        self.step.genInfo("Actual appliance: %s. Expected appliance: %s" % (actual_flow, expect_flow))
        if compareApplianceVersion(self.spsessions[0],'8.3.1'):
            assert_true(actual_flow in expect_flow or actual_flow in 'sip')
        elif compareApplianceVersion(self.spsessions[0],'8.1.9'):
            assert_true(actual_flow in expect_flow or actual_flow in 'filenet')
        else:
            assert_equal(actual_flow, expect_flow)

    def __parsePorts(self):
        self.step.genStep('Parse the ports list: %s' % self.ports)
        # name_3par,3par,protocol,tcp|5781-5783|5785|udp|5781-5783|5785
        portList = self.ports.split('|')
        protocol_udp_flag = False
        for portStr in portList:
            if portStr == 'udp':
                protocol_udp_flag = True
                continue
            elif portStr == 'tcp':
                protocol_udp_flag = False
                continue
            else:
                if protocol_udp_flag:
                    self.new_port_udp_list = self.__sliptPorts(portStr)
                else:
                    self.new_port_tcp_list = self.__sliptPorts(portStr)
        if self.new_port_udp_list != []:
            self.step.genInfo('Get the UDP port list %s' % self.new_port_udp_list)
        if self.new_port_tcp_list != []:
            self.step.genInfo('Get the TCP port list %s' % self.new_port_tcp_list)
        assert_true(self.new_port_udp_list != [] or self.new_port_tcp_list != [])

    def __sliptPorts(self, portStr):
        tempList = []
        if portStr.find('-') > 0:
            portTemp = portStr.split('-')
            startPort = int(portTemp[0])
            endPort = int(portTemp[1])
            for i in range(startPort, endPort+1):
                tempList.append(i)
        else:
            tempList.append(portStr)
        return tempList

    def __deleteACLPolicies(self,spsession):
        spsession.execute("no access-list %s 10" % self.acl)

    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.step.genStep('Delete ACL policy on both appliance')
            self.__deleteACLPolicies(self.spsessions[0])
            self.__deleteACLPolicies(self.spsessions[1])
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
