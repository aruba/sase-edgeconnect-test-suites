import pytest
from api.common.apmgm_dependency import *
from api.common.appliancecli import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficMultipleInterfacesDecideShaper
]
class TestShaperTrafficMultipleInterfacesDecideShaper(TestCase):
    """
    vxoa-3371:Shaper traffic multiple interfaces - Decide which shaper to use based on egress interface
    Decide which shaper to use based on egress interface
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.spa_wan1 = self.tb_para['SP3_APPIP']
        self.spb_wan1 = self.tb_para['SP4_APPIP']
        self.fTime = self.drive_data["flowTime"][0]
        self.bRate = self.drive_data["flowRate"][0]
        self.bCount = self.drive_data["byteCount"][0]
        self.tTime = self.drive_data["testTime"][0]
        self.ports = self.drive_data["ports"]
        self.apps = self.drive_data["apps"]
        self.tc = self.drive_data["trafficClass"]

        if self.tb_para['testbed_type'] == 'hardware':
            self.wan0 ='twan0'
            self.wan1= 'twan1'
        else:
            self.wan0 = 'wan0'
            self.wan1 = 'wan1'


    def __createTunnels(self, spsessions):
        deleteTunnel(spsessions)
        self.step.genStep("On both appliances spa and spb, create 2 tunnels for wan0 and wan1")
        for i,sess in enumerate(spsessions):
            a0 = self.spa_wan0 if i == 0 else self.spb_wan0
            b0 = self.spb_wan0 if i == 0 else self.spa_wan0
            a1 = self.spa_wan1 if i == 0 else self.spb_wan1
            b1 = self.spb_wan1 if i == 0 else self.spa_wan1
            sess.execute("interface tunnel tunnel_1 create %s %s 32 auto gre" % (a0, b0))
            sess.execute("interface tunnel tunnel_2 create %s %s 32 auto gre" % (a1, b1))
            sess.execute("interface tunnel tunnel_1 admin up")
            sess.execute("interface tunnel tunnel_2 admin up")
            sess.execute("interface tunnel tunnel_1 ipsec enable")
            sess.execute("interface tunnel tunnel_2 ipsec enable")

    def __verifyShaperTakeEffect(self, spsession, interface='wan', shaper='outbound', tc=2):
        """
            Get 'show shaper stats' output from appliance cli.
            Check what shaper take effect and verify if related traffic class have data
        """
        output = spsession.execute("show shaper stats")
        lines = output.split("\r\n")
        lines_count = len(lines)
        matched_shaper = "%s %s shaper" % (shaper, interface)
        for i in range(lines_count):
            # Get matched shaper
            if lines[i].strip() == matched_shaper:
                self.step.genStep("Matched shaper: %s" % matched_shaper)
                # Get matched traffic class
                matched_tc = lines[i+int(tc)+3].strip()
                self.step.genStep('Matched traffic class %s: "%s"' % (tc,matched_tc))
                # Verify if related traffic class have data
                self.step.genStep("Sent pkts: %s, bytes: %s" % (matched_tc.split()[6],matched_tc.split()[7]))
                assert_true(int(matched_tc.split()[6]) > 0 and int(matched_tc.split()[7]) > 0)
                break

    def test_ShaperTrafficMultipleInterfacesDecideShaper(self):
        # On both appliances sp1 and sp2, create 2 tunnels for each physical interfaces wan0 and wan1
        self.__createTunnels(self.spsessions)
        # Tunnels are created and up
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in self.spsessions:
            for i in range(10):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == 2:
                    break
                time.sleep(10)
        # On sp2, tcpperf server side, create inbound wan0 and wan1 shapers, keep default setting.
        self.step.genStep("On sp2, tcpperf server side, create inbound wan0 and wan1 shapers, keep default setting.")
        # To check flow go through wan0 and/or wan1 you need to enable shaper inbound wan by default
        self.spsessions[1].execute("shaper inbound wan enable")
        self.spsessions[1].execute("shaper inbound %s enable" % self.wan0)
        #self.spsessions[1].execute("shaper inbound wan0 enable")
        self.spsessions[1].execute("shaper inbound %s enable" % self.wan1)
        #self.spsessions[1].execute("shaper inbound wan1 enable")
        self.step.genStep('Verify shaper inbound wan0 wan1 enable')
        response = self.spsessions[1].execute("show shaper configured")

        if self.tb_para['testbed_type'] == 'hardware':
            assert_true('inbound twan0 shaper' in response and 'inbound twan1 shaper' in response)

        else:
            assert_true('inbound wan0 shaper' in response and 'inbound wan1 shaper' in response)

        #assert_true('inbound wan0 shaper' in response and 'inbound wan1 shaper' in response)
        # On both appliances sp1 and sp2, create 2 Route Policies.
        self.step.genStep('On both appliances sp1 and sp2, create 2 Route Policies.')
        for sess in self.spsessions:
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 comment ""')
            sp_version = getApplianceVersion(sess)
            if sp_version == '8.0':
                route_map_10 = 'protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any' % self.apps[0]
            else:
                route_map_10 = 'matchstr application:%s' % self.apps[0]
            sess.execute("route-map map1 10 match %s " % route_map_10)
            sess.execute("route-map map1 10 set tunnel tunnel_1 if-down pass-through")
            sess.execute("route-map map1 10 set tunnel tunnel_1 if-down pass-through")
            sess.execute('route-map map1 20 comment ""')
            if sp_version == '8.0':
                route_map_20 = 'protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any' % self.apps[1]
            else:
                route_map_20 = 'matchstr application:%s' % self.apps[1]
            sess.execute("route-map map1 20 match %s " % route_map_20)
            sess.execute("route-map map1 20 set tunnel tunnel_2 if-down pass-through")
            sess.execute("route-map map1 20 set tunnel tunnel_2 if-down pass-through")
            sess.execute('show route-map map1')
        # On sp2, add 2 Qos Policies, set proper application and traffic class to the rules.
        self.step.genStep('Delete all Qos Policies on sp2.')
        deleteQoSPolicies(self.spsessions[1])
        self.step.genStep('On sp2, add 2 Qos Policies.')
        self.spsessions[1].execute('qos-map map1 10 comment ""')
        sp_version = getApplianceVersion(self.spsessions[1])
        if sp_version == '8.0':
            qos_map_10 = "qos-map map1 10 match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any" % self.apps[0]
        else:
            qos_map_10 = "qos-map map1 10 match matchstr application:%s" % self.apps[0]
        qos_tc_10 = "qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan" % self.tc[0]
        self.spsessions[1].execute(qos_map_10)
        self.spsessions[1].execute(qos_tc_10)
        self.spsessions[1].execute('qos-map map1 20 comment ""')
        if sp_version == '8.0':
            qos_map_20 = "qos-map map1 20 match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any" % self.apps[1]
        else:
            qos_map_20 = "qos-map map1 20 match matchstr application:%s" % self.apps[1]
        qos_tc_20 = "qos-map map1 20 set traffic-class %s lan-qos trust-lan wan-qos trust-lan" % self.tc[1]
        self.spsessions[1].execute(qos_map_20)
        self.spsessions[1].execute(qos_tc_20)
        self.spsessions[1].execute('show qos-map map1')
        # Send 2 flows simultaneously for enough time.
        self.step.genStep('Send 2 tcp traffic from tga to tgb through ports %s.' % self.ports)
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.ports, self.bRate, self.fTime, self.bCount, 0)
        self.step.genInfo("%s seconds delay, Traffic Check Now" % self.tTime)
        time.sleep(int(self.tTime))
        # Stop traffic
        self.step.genStep("Stop traffic")
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        # Go to sp2 cli, run "show shaper stats" to check what shaper take effect.
        self.step.genStep('Go to sp2 cli, run "show shaper stats" to check what shaper take effect.')

        self.__verifyShaperTakeEffect(self.spsessions[1], interface=self.wan0, shaper='inbound', tc=self.tc[0])
        self.__verifyShaperTakeEffect(self.spsessions[1], interface=self.wan1, shaper='inbound', tc=self.tc[1])
        # self.__verifyShaperTakeEffect(self.spsessions[1], interface='wan0', shaper='inbound', tc=self.tc[0])
        # self.__verifyShaperTakeEffect(self.spsessions[1], interface='wan1', shaper='inbound', tc=self.tc[1])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            deleteRoutePolicies(self.spsessions[0])
            deleteRoutePolicies(self.spsessions[1])
            deleteQoSPolicies(self.spsessions[1])
            resetTunnel(self.spsessions, self.sps)
            clearAllTgInfos(self.tgs)
            self.spsessions[1].execute("no shaper inbound %s" % self.wan0)
            self.spsessions[1].execute("no shaper inbound %s" % self.wan0)
            # self.spsessions[1].execute("no shaper inbound wan0")
            # self.spsessions[1].execute("no shaper inbound wan1")
            self.spsessions[1].execute("no shaper inbound wan")
            self.spsessions[1].execute("write memory")
            self.spsessions[1].close()
            self.spsessions[0].close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
