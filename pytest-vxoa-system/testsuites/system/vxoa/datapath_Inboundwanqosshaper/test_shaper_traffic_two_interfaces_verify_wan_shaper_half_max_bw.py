import pytest
from api.common.apmgm_dependency import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficTwoVerifyWanShaperHalfBw
]
class TestShaperTrafficTwoVerifyWanShaperHalfBw(TestCase):
    """
    vxoa-3397:Shaper Traffic 2 interfaces 1 shaper: wan - the Max BW should be aproximatly 1/2
    For no shaper configured on added interfaces, wan1 and wan0, wan shaper settings gets used,
    and the Max BW should be aproximatly 1/2 what the UI says it should be
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.wanemsession0 = createWanemCliSession(0)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.max_bw = int(applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW'])
        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.tunnels = [
            [self.spa_wan0, self.spb_wan0]
        ]
        self.bRate = 5000000
        self.bCount = 10000000000000
        self.fTime = 150
        self.tTime = 120

        self.ports = [2513, 5631]
        self.tc = [2, 3]
        self.tcMaxBw = [100, 100]
        self.routeMap = [
            [10, 'citrix-ima', 'tunnel tunnel_1', 'pass-through'],
            [20, 'pcanywhere', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'citrix-ima', 2],
            [20, 'pcanywhere', 3]
        ]

    def test_ShaperTrafficTwoVerifyWanShaperHalfBw(self):
        # erase system network memory
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        # On both appliances spa and spb, create 2 tunnels for wan0 and wan1
        deleteTunnel(self.spsessions)
        self.step.genStep("On both appliances spa and spb, create 2 tunnels for wan0 and wan1")
        for i, sess in enumerate(self.spsessions):
            a0 = self.spa_wan0 if i == 0 else self.spb_wan0
            b0 = self.spb_wan0 if i == 0 else self.spa_wan0
            sess.execute("interface tunnel tunnel_1 create %s %s 32 auto gre" % (a0, b0))
            sess.execute("interface tunnel tunnel_1 ipsec enable")
            sess.execute("interface tunnel tunnel_1 admin up")
        # Tunnels are created and up/active
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in self.spsessions:
            count = 0
            for i in range(20):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == 1:
                    break
                time.sleep(10)
            assert_equal(count, 1)

        # Config shaper inbound wan0  and wan1
        self.step.genStep("On spa, enable shaper inbound wan0 wan wan1")
        for i, sess in enumerate(self.spsessions):
            sess.execute("no shaper inbound wan1")
            sess.execute("no shaper inbound wan0")
            sess.execute("no shaper inbound wan")
            sess.execute("shaper inbound wan enable")
            for j, bw in enumerate(self.tcMaxBw):
                sess.execute("shaper inbound wan traffic-class %s max-bandwidth %s" % (self.tc[j], bw))
            sess.execute("show shaper configured")

        # Config Route Policies
        for sess in self.spsessions:
            # Delete old Route Policies
            self.step.genStep('Delete all Route Policies on spa.')
            deleteRoutePolicies(sess)
            # Get appliance version
            sp_version = getApplianceVersion(sess)
            self.step.genStep('Get appliance version: %s' % sp_version)
            # Add new Route Policies
            self.step.genStep('Add new Route Policies')
            for rp in self.routeMap:
                route_idx = 'route-map map1 %s ' % rp[0]
                if sp_version == '8.0':
                    route_mat = "match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any" % rp[1]
                else:
                    route_mat = "match matchstr application:%s" % rp[1]
                route_dst = 'set %s ' % rp[2]
                route_fb = "if-down %s" % rp[3] if rp[3] else ""
                sess.execute(route_idx + 'comment ""')
                sess.execute(route_idx + route_mat)
                sess.execute(route_idx + route_dst + route_fb)
                sess.execute(route_idx + route_dst + route_fb)
            # Show Current Route Policies
            sess.execute('show route-map map1')

        # Config Qos Policies
        for sess in self.spsessions:
            # Delete old Qos Policies
            self.step.genStep('Delete all Qos Policies')
            deleteQoSPolicies(sess)
            # Get appliance version
            sp_version = getApplianceVersion(sess)
            self.step.genStep('Get appliance version: %s' % sp_version)
            # Add new Qos Policies
            self.step.genStep('Add new Qos Policies')
            for qos in self.qosMap:
                qos_idx = 'qos-map map1 %s ' % qos[0]
                if sp_version == '8.0':
                    qos_mat = "match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any" % qos[1]
                else:
                    qos_mat = "match matchstr application:%s" % qos[1]
                qos_tc = "set traffic-class %s lan-qos trust-lan wan-qos trust-lan" % qos[2]
                sess.execute(qos_idx + 'comment ""')
                sess.execute(qos_idx + qos_mat)
                sess.execute(qos_idx + qos_tc)
            # Show Current Qos Policies
            sess.execute('show qos-map map1')

        # Reboot Appliance
        for sess in self.spsessions:
            self.step.genStep("Reboot to clean traffic stats")
            sess.execute("write memory")
            sess.execute("reboot")
            assert_true(session.waitForAppliancesToReboot([sess]))
            sess.close()
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
        # Regain appliance session
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.spsessions[1] = ApplianceSession(self.sps[1])

        # Send 2 simultaneous flows on one shaper for long enough to see max data rates data on server side
        self.step.genStep('Send 2 simultaneous flows on ports: %s.' % self.ports)
        sendTrafficsOnPortsByTcpPerf(self.tgs[0], self.tgs[1], self.ports, self.bRate, self.fTime, self.bCount, 0)
        self.step.genInfo("%s seconds delay, Traffic Check Now" % self.tTime)
        time.sleep(int(self.tTime))

        # Check shaper stats to verify inbound wan shaper settings get used.
        self.step.genStep('Check inbound wan shaper take effect and verify if related traffic class have data')
        output = self.spsessions[0].execute("show shaper stats")
        lines = output.split("\r\n")
        lines_count = len(lines)
        for i in range(lines_count):
            if lines[i].strip() == "inbound wan shaper":
                for num in self.tc:
                    matched_tc = lines[i + int(num) + 3].strip()
                    self.step.genStep('Matched traffic class %s: "%s"' % (num, matched_tc))
                    # Verify if related traffic class have data
                    self.step.genStep("Sent pkts: %s, bytes: %s" % (matched_tc.split()[6], matched_tc.split()[7]))
                    assert_true(int(matched_tc.split()[6]) > 0 and int(matched_tc.split()[7]) > 0)
                break

        # Verify traffic class data rates
        # Get traffic stats
        traffic_stats = getTcpPerfStats(self.tgs[0], self.ports)
        #self.step.genInfo('getTcpPerfStats: %s' % traffic_stats)
        # Verify traffic class data rates should accord with the allocation.
        self.step.genStep('Verify traffic class data rates should accord with the allocation: %s' % self.tcMaxBw)
        act_bws = []
        for num, fs in enumerate(traffic_stats):
            txAve = self.__getTxAve(fs)
            act_bws.append(txAve)
            bw = (self.max_bw * self.tcMaxBw[num]) / 100
            self.step.genInfo("Flow Port: %s, TX_Ave: %s, Max_Bw: %s" % (self.ports[num], txAve, bw))
            # The 2 traffic classes(real-time, interactive) data rate should be aproximatly 1/2 of max BW.
            self.step.genStep('Verify 2 traffic classes data rates should be aproximatly 1/2 of max BW.')
            assert_true(txAve <= bw or abs(txAve - self.max_bw/2) <= 200)

    def __getTxAve(self, stats, offset=10, reverse=0, limit=0):
        retList = stats.split("\r\n")
        # reverse=1 then only calculate average of the last (limit - offset) rows
        if reverse == 1:
            retList = reversed(retList)
        retVal = 0
        cnt = 0
        aCnt = 0
        sumTx = 0
        for rt in retList:
            if re.search('^ ', rt) and len(rt) > 1:
                # skip the header rows
                if rt.split()[0] != 'Time':
                    # skip offset
                    if cnt >= offset:
                        sumTx = sumTx + int(rt.split()[4])
                        aCnt += 1
                # limit=0 calculate average of all, otherwise only calculate average of the (limit - offset) rows
                if limit > 0 and cnt > limit:
                    break
                cnt += 1
        if aCnt:
            retVal = sumTx / aCnt
        return retVal

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByTcpPerf(self.tgs[0], self.tgs[1])
            clearAllTgInfos(self.tgs)
            # remove route/qos policies before reset tunnel
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
                deleteQoSPolicies(sess)
            # reset tunnel will fail if tunnel is in use
            resetTunnel(self.spsessions, self.sps)
            for sess in self.spsessions:
                sess.execute("no shaper inbound wan")
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
