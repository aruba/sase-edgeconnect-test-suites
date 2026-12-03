import pytest
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_udp_tcp_port_te_576
]
class TestAVCAppDefinitionTrafficToTCPPortTE576(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    TE-576: Automation task for customer defect VXOA-47899 <redacted-ip> flows and flow details fail to display custom defined application definition - impacting reporting
    author: lyang
    """

    def init(self):
        self.app_definition_type = self.drive_data['app_definition_type'][2]
        self.udp_port = 9002
        self.port = 10123
        self.protocol = 6
        self.protocol_name = "test-tcp-10123"
        self.protocol_desc = "test_TCP_Port"

    def before(self):
        self.configACLPolicy()
        self.createPortProtocol()
        self.verifyPortProtocolOnGMS()
        self.verifyAppDefinitionOnAppliance()

    def systemVxoaAvcAppDefinitionTemp(self):
        self.__enableLocalSubnets()

        self.before()
        # Step 1: Add a tcp-port application definition for port 10123 and give it a name test-tcp-10123
        self.overlaysSetupAndApply()
        abortSendTrafficsByIperf(self.tgb, self.tga)
        self.sendTraffic(prot='udp')
        abortSendTrafficsByIperf(self.tgb, self.tga)
        self.sendTraffic(prot='tcp')

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def createPortProtocol(self):
        self.step.genStep("Add the new application definition with type IP Protocol/UDP Port/TCP Port.")
        port_protocol_data = {
            "port": self.port,
            "protocol": self.protocol,
            "name": self.protocol_name,
            "description": self.protocol_desc,
            "priority": 50,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol), port_protocol_data)

    def verifyPortProtocolOnAppliance(self, loops=100):
        self.step.genStep("The new/updated application definition with type IP Protocol is reflected on the appliance.")
        if self.beyond817:
            self.step.genInfo(
                "Check whether this new app definition is in /var/opt/tms/portProtocolClassification/portProtocolClassificationPortRange")
        else:
            self.step.genInfo(
                "Check whether this new app definition is in /var/opt/tms/portProtocolClassification/portProtocolClassification")

        applianceCliToShell(self.spsessions[0])

        foundflag = 0
        for i in range(loops):
            if self.beyond817:
                cmd_cd = "grep '%s' /var/opt/tms/portProtocolClassification/portProtocolClassificationPortRange" % self.protocol_desc
            else:
                cmd_cd = "grep '%s' /var/opt/tms/portProtocolClassification/portProtocolClassification" % self.protocol_desc
            response = self.spsessions[0].execute(cmd_cd)
            lines = response.split("\r\n")
            lines_count = len(lines)

            for j in range(lines_count):
                # 0|200|test|50||test Protocol
                # 1015|17|test|50||test UDP Port
                row = lines[j].strip().split("|")
                if row[0] == str(self.port) and row[1] == str(self.protocol) and row[2] == self.protocol_name and row[5] == self.protocol_desc:
                    if self.app_definition_type == "IP Protocol":
                        self.step.genStep("The new/updated app definition is %s %s." % (self.protocol, self.app_definition_type))
                    else:
                        self.step.genStep("The new/updated app definition is %s %s." % (self.port, self.app_definition_type))
                    foundflag = 1
                    break
                else:
                    time.sleep(5)

            if foundflag == 1:
                break
            time.sleep(2)
        if foundflag == 0:
            assert_true(False, "Don't find the new/updated app definition.")

        applianceShellToCli(self.spsessions[0])

    def verifyPortProtocolOnGMS(self):
        self.step.genStep("The new/updated application definition with type IP Protocol/UDP Port/TCP Port is added/updated successfully on GMS.")
        resourceKey = "?resourceKey=userDefined"
        portProtocolConfig = getGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_GET%resourceKey)
        self.step.genInfo("portProtocolConfig: %s" % portProtocolConfig)

        if portProtocolConfig[str(self.port)][0]['disabled']:
            if self.beyond817:
                if self.protocol == 6:
                    self.protocol_name = "tcp:%s" % self.port
                if self.protocol == 17:
                    self.protocol_name = "udp:%s" % self.port
            else:
                self.protocol_name = "unknown"

        if self.app_definition_type == "IP Protocol":
            assert_equal(portProtocolConfig[str(self.port)][0]['protocol'], self.protocol)
        else:
            assert_equal(portProtocolConfig[str(self.port)][0]['port'], str(self.port))
        time.sleep(5)

    def sendTraffic(self, prot):
        if prot == "udp":
            self.sendTafficUDPPort()
        elif prot == "tcp":
            self.sendTafficTCPPort()

    def sendTafficUDPPort(self):
        self.step.genStep('Abort the traffics.')
        abortSendTrafficsByIperf(self.tgb, self.tga)
        time.sleep(5)
        self.step.genStep('Send 1000 udp flows to %s...' % self.udp_port)
        self.__clearFlows()
        self.udp_or_tcp = "udp"
        self.step.genInfo('nohup iperf -s -u -p %s &' % self.udp_port)
        self.tgb['tgsess'].execute('nohup iperf -s -u -p %s &' % self.udp_port)
        for i in range(10):
            self.step.genInfo('nohup iperf -c %s -u -p %s -P 1000 -t 120  &' % (self.tgb['datapath_ip'], self.udp_port))
            self.tga['tgsess'].execute('nohup iperf -c %s -u -p %s -P 1000 -t 120  &' % (self.tgb['datapath_ip'], self.udp_port))
            time.sleep(3)
            if i >= 10:
                return

        self.verifyFlowDetails(ports=[str(self.udp_port)])

    def sendTafficTCPPort(self):
        self.step.genStep('Abort the traffics.')
        abortSendTrafficsByIperf(self.tgb, self.tga)
        time.sleep(3)

        self.step.genStep('Send traffic...')
        self.__clearFlows()
        self.udp_or_tcp = "tcp"
        self.step.genInfo('nohup iperf -s -p %s &' % self.port)
        self.tgb['tgsess'].execute('nohup iperf -s -p %s &' % self.port)
        self.step.genInfo('nohup iperf -c %s -p %s -t 120  &' % (self.tgb['datapath_ip'], self.port))
        self.tga['tgsess'].execute('nohup iperf -c %s -p %s -t 1200  &' % (self.tgb['datapath_ip'], self.port))

        self.verifyFlowDetails(ports=[str(self.port)])

    def verifyFlowDetails(self, loops=20, other_app='no', ports=[], priority='10'):
        self.step.genStep('Verify flow is displayed.')
        flag = 0
        application_name = None
        if self.udp_or_tcp == 'udp':
            application_name = 'udp:%s' % self.udp_port
        elif self.udp_or_tcp == 'tcp':
            application_name = self.protocol_name
        else:
            assert_false(application_name == None)

        for i in range(loops):
            flows = self.getFlows([3, 17, 26, 27], other_app, ports=ports)
            self.step.genInfo("---------Loop: %s, Flow size: %s." % (i + 1, len(flows)))
            for j in range(len(flows)):
                self.step.genInfo("---------application_name:%s, Flow[%s]: %s." % (application_name, j, flows[j]))

                if application_name.lower() == flows[j][0].lower() and flows[j][1] in str(ports) and flows[j][2] == self.udp_or_tcp:
                    self.step.genStep('Application: %s and Port: %s and protocol: %s, show in the current flow' % (
                    application_name, str(ports), self.udp_or_tcp))

                    flag = 1
                    break
            if flag == 1:
                break
            else:
                time.sleep(1)

        if flag == 0:
            assert_true(False, "Don't find the matched app definition in the current flow.")

        self.step.genStep('Abort the traffics.')
        abortSendTrafficsByIperf(self.tgb, self.tga)

    def __clearFlows(self):
        for i,sess in enumerate(self.spsessions):
            sess.execute('active-flows reset-all')
        time.sleep(5)

    def overlaysSetupAndApply(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)

        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with traffic access policy(acl) set as '%s' and apply it to appliances." % (ol, self.acl_name))
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, 'match': {'acl': self.acl_name},
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]}, 'overlayFallbackOption': 1}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 20 secs.")
        time.sleep(60)

        self.step.genStep("Verify route policies are applied by overlay.")
        for spsession in self.spsessions:
            result = spsession.execute("show route-map map1")
            assert_true(self.acl_name in result)
            assert_true('%s overlay' % ol in result)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def configACLPolicy(self):
        self.step.genStep('Add ACL policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep('Add acl policy on appliance %s ' % app)
            sess.execute('access-list %s 10 permit matchstr protocol:tcp,either_port:%s' % (self.acl_name, self.port))
        time.sleep(3)

    def addLanRoutes(self):
        self.step.genStep('Add LAN route on appliance A')

        if self.beyond817:
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s dir from-wan') % self.tga['datapath_ip'].strip())
        else:
            self.spsessions[0].execute(('ip datapath route 0.0.0.0 /0 %s metric 10') % (self.tga['datapath_ip'].strip()))
        time.sleep(3)


    def after(self):
        self.deleteLanRoutes()

    def test_avc_app_definition_traffic_to_udp_tcp_port_te_576(self):
        self.systemVxoaAvcAppDefinitionTemp()
