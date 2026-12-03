import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import re

import base64


class SystemVxoaOverlaysAVCDomainTemp(FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Add a new ACL(rule) on both appliances.(eg:ACL policy set "Domain" with *microsoftonline.com and application with "dns")
    2. Add a new overlay with option 'Use ACL to Match Traffic' and apply it to appliances.
    3. Verify 1 overlay and 1 underlay tunnel are created and up - active..
    4. Send matched traffic from tga to tgb.
    5. Verify traffic is transmitted via overlay tunnel.
    6. Check flows details information and also the application in the flows details.
    author: jli
    """

    def init(self):
        pass

    # Overload the 'after' method for some special cases
    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # self.tunnelName = getTunnelInfo(self.spsessions)
        # Add ACL name
        self.acl_name = genRandomChar("alphabet", 8)
        # Default traffic type:destination_tunnel
        self.traffic_to_type = self.drive_data['traffic_to_type'][0]
        self.tgb_eth1_ip = self.tb_para['TG2_DPIP']
        # Get TGb eth1 IP/Subnet
        self.tgb_src_ip = self.__generateTgbIp(self.tgb_eth1_ip)
        self.domain = self.drive_data['domain'][0]
        # Server:login.microsoftonline.com:443
        self.server_name = self.drive_data['server'][0]
        self.port = self.drive_data['server'][1]
        # QOS
        self.traffic_class_number = '1'
        self.lan_dscp_configured = self.drive_data['lan_dscp_configured'][0]
        self.wan_dscp_configured = self.drive_data['lan_dscp_configured'][0]
        # Geo-Location
        self.geo_location = self.drive_data['geo_location'][0]
        self.sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.beyond816 = compareApplianceVersion(self.spsessions[0], "8.1.6")
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond8192 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0357')))
        self.beyond8193 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0358')))
        self.beyond821 = compareApplianceVersion(self.spsessions[0], '8.2.1')
        self.beyond904 = compareApplianceVersion(self.spsessions[0], "9.0.4")
        self.beyond8360 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0379')))
        if self.beyond821:
            self.advertize = ""
        else:
            self.advertize = "advertize enable"
        self.init()

    def SystemVxoaOverlaysAVCDomainTemp(self):
        self.configACLPolicy()
        self.overlaysSetupAndApply()
        # self.__enableLocalSubnets('enable')
        self.__addLanRoutes()
        self._addSubnet()
        self.configRoutePolicy()
        self.configQosPolicy()

        self.checkTcpdumpOnTG()
        self.verifyFlowsDetails()
        self.verifyFlowTable()
        self.after()
        self.__verifyLogNoErr()

    def configACLPolicy(self):
        pass

    def configRoutePolicy(self):
        pass

    def configQosPolicy(self):
        pass

    def __addLanRoutes(self):
        # LAN routes provide next-hop addresses for traffic going to LAN-side networks that are not directly connected to an in-line (bridge mode) appliance.
        self.step.genStep('Add LAN route on appliance A')
        if self.beyond817:
            self.spsessions[0].execute(("subnet 0.0.0.0/0 nexthop %s dir from-wan") % self.tga['datapath_ip'].strip())
            self.spsessions[0].execute(("subnet 0.0.0.0/0 nexthop %s metric 51") % self.tga['datapath_ip'].strip())
        else:
            self.spsessions[0].execute(('ip datapath route 0.0.0.0 /0 %s metric 10') % (self.tga['datapath_ip'].strip()))
        time.sleep(3)

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def overlaysSetupAndApply(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)

        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with traffic access policy(acl) set as '%s' and apply it to appliances." % (ol, self.acl_name))
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, 'match': {'acl': self.acl_name},
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]},
                "internetPolicy":{"policyList":["backhaul_via_overlay"], "localBreakout":{"primary":[],"backup":[]}},
                "overlayFallbackOption": 1}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 20 secs.")
        time.sleep(60)

        self.step.genStep("Verify route policies with priority 20000 or 20001 are applied by overlay.")
        for spsession in self.spsessions:
            result = spsession.execute("show route-map map1 20000")
            result_2 = spsession.execute("show route-map map1 20001")

            if (self.acl_name in result_2):
                assert_true('%s overlay' % ol in result_2)
            elif (self.acl_name in result):
                assert_true('%s overlay' % ol in result)
            else:
                assert_true(False)

    def _addSubnet(self):
        self.step.genStep(('Add Subnet 0.0.0.0/0 on appliance A'))
        self.spsessions[0].execute(("subnet 0.0.0.0/0 %s") % self.advertize)

    def __generateTgbIp(self, ip_sp):
        return '.'.join(re.split(r'\.', ip_sp)[0:3]) + ".0"

    def abortOpensslFlows(self):
        self.step.genStep('Abort send traffics by command: killall openssl')
        self.tgb['tgsess'].execute('killall openssl')
        self.tga['tgsess'].execute('killall openssl')

    def checkTcpdumpOnTG(self, isResultNull=False):
        # Clear the local DNS cache on tgb
        # Verify eth1 side and (DNS)port 53
        # Run tcpdump on client side TG
        self.step.genStep('Run tcpdump on local side TG.')
        hup_file = "/tmp/tcpdumpTemp.log"
        self.tgb['tgsess'].execute("rm -f %s" % hup_file)
        cliCmd = "nohup tcpdump -i eth1 port 53 > %s &" % (hup_file)
        self.step.genInfo("run %s" % cliCmd)
        self.tgb['tgsess'].execute(cliCmd)

        self.step.genStep('Clear the local DNS cache on tgb')
        self.tgb['tgsess'].execute('/etc/init.d/nscd restart')
        # Send traffic with openssl
        self.step.genStep('Send traffic for 30 seconds and stop it.')
        self.tgb['tgsess'].execute("openssl s_client -connect %s:%s > /dev/null &" % (self.server_name, self.port))
        time.sleep(30)
        self.abortOpensslFlows()

        # Terminate tcpdump and analyze the logs
        self.step.genStep('Terminate tcpdump.')
        self.tgb['tgsess'].execute("killall -2 tcpdump")
        time.sleep(15)
        tcpDump = self.tgb['tgsess'].execute('cat %s' % hup_file)
        self.step.genInfo(tcpDump)
        self.step.genInfo('Tgb eth1 ip: %s and domain server:%s' % (self.tgb_eth1_ip, self.server_name))
        if isResultNull:
            assert_false((self.tgb_eth1_ip in tcpDump) or (self.tgb['name'] in tcpDump))
            assert_false(self.server_name in tcpDump)
        else:
            assert_true((self.tgb_eth1_ip in tcpDump) or (self.tgb['name'] in tcpDump))
            assert_true(self.server_name in tcpDump)
        self.tgb['tgsess'].execute("rm -f %s" % hup_file)

    def verifyFlowsDetails(self):
        if self.traffic_to_type != 'destination_tunnel':
            # Check appliance B
            assert_true(self.verifyFlowsDetailsPolicySection(priority='default', other_app='yes'))
        else:
            assert_true(self.verifyFlowsDetailsPolicySection(priority='20000', other_app='no'))

    def verifyFlowsDetailsPolicySection(self, priority='20000', other_app='no', policy='Route'):
        self.__clearFlows()
        if other_app != 'no':
            app = 'B'
        else:
            app = 'A'
        self.step.genStep('Verify Flow details[port: %s]: %s policy: map1 and priority:%s on Appliance %s' % (
        self.port, policy, priority, app))
        json_data = {}
        for i in range(10):
            self.step.genStep('Loop [%s]----Verify flow details.' % (i))
            self.sendOpensslCommand()
            json_data = self.getFlowDetails(other_app)
            if json_data != {}:
                json_data = json_data['General'][policy]
                self.step.genInfo(json_data)
                pri_key = [x for x in list(json_data.keys()) if 'Priority in Map' in x][0]
                self.step.genInfo('Actual map:%s ,priotity:%s' % (json_data['Map Name'], json_data[pri_key]))
                self.step.genInfo('Expected map:map1 ,priotity:%s' % priority)
                if json_data['Map Name'] == 'map1' and priority in json_data[pri_key]:
                    if policy == 'QoS':
                        self.__verifyQosInFlowDetails(json_data)
                    if policy == 'Optimization':
                        self.__verifyOptInFlowDetails(json_data)
                    return True
            self.step.genInfo('Wait for 5 seconds.')
            time.sleep(5)
        return False

    def __clearFlows(self):
        for i, sess in enumerate(self.spsessions):
            sess.execute('active-flows reset-all')
        time.sleep(3)

    def sendOpensslCommand(self):
        self.step.genInfo('Clear the local DNS cache on tgb')
        self.tgb['tgsess'].execute('/etc/init.d/nscd restart')
        self.step.genInfo("Using command:openssl s_client -connect %s:%s " % (self.server_name, self.port))
        self.tgb['tgsess'].execute("openssl s_client -connect %s:%s > /tmp/openssl_output.txt &" % (self.server_name, self.port))
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)
        self.step.genInfo("%s" % self.tgb['tgsess'].execute("cat /tmp/openssl_output.txt"))

    def getFlowDetails(self, other_app):
        json_data = {}
        if self.port == '53':
            json_data = self.getFlowDetailRest(col=17, val=self.port, other_app=other_app)
        else:
            if self.beyond8192:
                json_data = self.getFlowDetailRest(col=45, val=self.server_name, other_app=other_app)
            else:
                json_data = self.getFlowDetailRest(col=-1, val=self.server_name, other_app=other_app)
        return json_data

    def verifyFlowTable(self):
        # Generate SSL Traffic via openssl s_client on client tg
        # Get flows for specified columns, please see below col_name(col_num)
        # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27),
        if self.traffic_to_type != 'destination_tunnel':
            self.step.genStep("Check the flow details on Appliance B")
            flow = self.getFlows([3, 9, 16, 27], other_app='yes', ports=self.port)
            self.step.genInfo('Flow table: %s' % flow)
            actual_flow = flow[0][3]
            expect_flow = self.traffic_to_type
        else:
            self.step.genStep('Check the flow details on appliance A')
            flow = self.getFlows([3, 9, 16, 27], other_app='no', ports=self.port)
            self.step.genInfo('Flow table: %s' % flow)
            actual_flow = flow[0][3]
            expect = getTunnelInfo(self.spsessions[0])['name']
            if self.beyond8360 or self.beyond904:
                self.step.genStep("tunnel name ---- %s" % expect)
                expect_name = expect
                expect_flow = ''.join(expect_name)

            elif self.beyond816:
                self.step.genStep("tunnel name ---- %s" % expect)
                #expect_name = re.findall(r'(.*)\(bondedTunnel_1\)', expect)
                expect_name = re.findall(r'(.*)\(', expect)
                expect_flow = ''.join(expect_name)

            else:
                expect_name = re.search(r'\(.*\)', expect)
                expect_flow = expect_name.group()[1:-1]

        self.step.genInfo("Actual Tunnel: %s. Expected Tunnel: %s" % (actual_flow, expect_flow))
        assert_equal(actual_flow, expect_flow)

    def __verifyQosInFlowDetails(self, json_data):
        self.step.genInfo('Get spa version: %s' % self.sp_version)
        if self.sp_version > 814 or self.sp_version == 0:
            traffic_class = json_data['Traffic Class Configured']
        else:
            traffic_class = json_data['Traffic Class']

        self.step.genStep('Verify the flows details that QoS shows the correct traffic class number:%s' % self.traffic_class_number)
        self.step.genInfo("Actual traffic class number: %s. Expected traffic class number: %s" % (traffic_class, self.traffic_class_number))
        assert_equal(traffic_class, self.traffic_class_number)

        self.step.genStep('Verify the flows details that QoS shows the correct LAN DSCP Configured:%s' % self.lan_dscp_configured)
        self.step.genInfo("Actual LAN DSCP Configured: %s Expected LAN DSCP Configured: %s" % (json_data['LAN DSCP Configured'], self.lan_dscp_configured))
        assert_equal(json_data['LAN DSCP Configured'], self.lan_dscp_configured)

        self.step.genStep('Verify the flows details that QoS shows the correct WAN DSCP Configured:%s' % self.wan_dscp_configured)
        self.step.genInfo("Actual WAN DSCP Configured: %s Expected WAN DSCP Configured: %s" % (json_data['WAN DSCP Configured'], self.wan_dscp_configured))
        assert_equal(json_data['WAN DSCP Configured'], self.wan_dscp_configured)

    def __verifyOptInFlowDetails(self, json_data):
        pass

    def __verifyLogNoErr(self):
        self.step.genStep("Check /var/log/messages on appliance, verify there aren't any sysd & tunneld errors.")
        response = self.spsessions[0].execute("show log matching 'sysd.ERR'").splitlines()
        response = [x for x in response if "show log matching" not in x and x != '']
        assert_false(response)

    def deleteAllACLPolicies(self):
        for i, spsession in enumerate(self.spsessions):
            app = 'A'
            if i != 0: app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = spsession.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: spsession.execute("no access-list %s" % x), acl))

    def restoreDnsServerName(self):
        # sed -i 's/<redacted-ip>/<redacted-ip>/g' /etc/resolv.conf
        pass

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.abortOpensslFlows()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.step.genStep("Wait for 30 seconds")
            time.sleep(30)

            deleteRoutePolicies(self.spsessions[0])
            deleteRoutePolicies(self.spsessions[1])
            deleteQoSPolicies(self.spsessions[0])
            deleteQoSPolicies(self.spsessions[1])
            self.deleteAllACLPolicies()
            self.step.genStep('Delete LAN route on appliance A')
            if self.beyond817:
                self.spsessions[0].execute(('no subnet 0.0.0.0/0 nexthop %s') % self.tga['datapath_ip'].strip())
            else:
                self.spsessions[0].execute(('no ip datapath route 0.0.0.0 /0 %s') % (self.tga['datapath_ip'].strip()))

            self.step.genStep(('Delete subnet 0.0.0.0/0'))
            self.spsessions[0].execute(("no subnet 0.0.0.0/0"))

            #self.step.genStep("Disable option 'Automatically include local subnets'.")
            #self.__enableLocalSubnets('disable')

            self.step.genStep("Restore tunnel on appliances.")
            resetTunnel()
            self.restoreDnsServerName()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
