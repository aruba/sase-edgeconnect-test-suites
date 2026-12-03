import pytest
import time

from api.common.apmgm_dependency import *
import copy
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficTwoEightFlowsToTestOverSubscription
]
class TestShaperTrafficTwoEightFlowsToTestOverSubscription(FlowsHelpers,TestCase):
    """
    vxoa-3393:Shapper Traffic 2 interfaces - 8 flows to test over subscription
    8 flows, 2 interfaces at 4 flows per interface to test over subscription, wan0 and wan1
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
        self.spa_wan1 = self.tb_para['SP3_APPIP']
        self.spb_wan1 = self.tb_para['SP4_APPIP']
        self.tunnels = [
            [self.spa_wan0, self.spb_wan0],
            [self.spa_wan1, self.spb_wan1]
        ]
        self.bRate = 5000000
        self.bCount = 10000000000000
        self.fTime = 300
        self.tTime = 120

        self.apps = ['default', 'real-time', 'interactive', 'best-effort']
        self.uda = [['aol', 'aol_im'], ['t_120', 'citrix-ima'], ['pcanywhere', '3par'], ['cvs', 'ftps']]
        self.ports = [5191, 4443, 1503, 2513, 5631, 5781, 2401, 989]
        self.tc = [1, 2, 3, 4]
        self.tcMaxBw = [30, 30, 20, 20, 20, 20, 30, 30]
        self.tcPriority = [1, 1, 1, 1, 1, 1, 1, 1]
        self.routeMap = [
            [10, 'aol', 'tunnel tunnel_1', 'pass-through'],
            [20, 't_120', 'tunnel tunnel_1', 'pass-through'],
            [30, 'pcanywhere', 'tunnel tunnel_1', 'pass-through'],
            [40, 'cvs', 'tunnel tunnel_1', 'pass-through'],
            [50, 'aol_im', 'tunnel tunnel_2', 'pass-through'],
            [60, 'citrix-ima', 'tunnel tunnel_2', 'pass-through'],
            [70, '3par', 'tunnel tunnel_2', 'pass-through'],
            [80, 'ftps', 'tunnel tunnel_2', 'pass-through']
        ]
        self.qosMap = [
            [10, 'default', 1],
            [20, 'real-time', 2],
            [30, 'interactive', 3],
            [40, 'best-effort', 4]
        ]
        self.orig_uda_groups = []
        # True/False case sensitive in REST APIs POST;
        self.modAppGroups = {"data": {}, "options": {"delDependent": "true", "merge": "false"}}
        self.reboot_required = True
        # Set tunnels Max BW Kbps.
        self.mxd = 20
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")

    def getTxAve(self, stats, offset=10, reverse=0, limit=0):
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

    def test_ShaperTrafficTwoEightFlowsToTestOverSubscription(self):
        # erase system network memory
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        # On spa to spb, set max data rate to 20kbps
        # create tunnels for each of the 2 physical interfaces wan0 wan1.
        deleteTunnel(self.spsessions)
        self.step.genStep("On both appliances spa and spb, create 2 tunnels for wan0 and wan1")
        for i, sess in enumerate(self.spsessions):
            a0 = self.spa_wan0 if i == 0 else self.spb_wan0
            b0 = self.spb_wan0 if i == 0 else self.spa_wan0
            a1 = self.spa_wan1 if i == 0 else self.spb_wan1
            b1 = self.spb_wan1 if i == 0 else self.spa_wan1
            sess.execute("interface tunnel tunnel_1 create %s %s %s %s gre" % (a0, b0, self.mxd, self.mxd))
            sess.execute("interface tunnel tunnel_1 ipsec enable")
            sess.execute("interface tunnel tunnel_1 admin up")
            sess.execute("interface tunnel tunnel_2 create %s %s %s %s gre" % (a1, b1, self.mxd, self.mxd))
            sess.execute("interface tunnel tunnel_2 ipsec enable")
            sess.execute("interface tunnel tunnel_2 admin up")
        # Tunnels are created and up/active
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in self.spsessions:
            count = 0
            for i in range(10):
                response = sess.execute("show tunnel summary")
                #count = response.count("Up - Active")
                count = re.findall("(tunnel_\d\s+up\s+Up - Active)",response)
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if len(count) == 2:
                    break
                time.sleep(10)
            assert_equal(len(count), 2)
        #self.verifyTunnelsCount(self.spsessions, max_tun=2)
        # Config shaper inbound wan0  and wan1
        self.step.genStep("On spa, enable shaper inbound wan0 wan wan1")
        for i, sess in enumerate(self.spsessions):
            sess.execute("no shaper inbound wan1")
            sess.execute("no shaper inbound wan0")
            sess.execute("no shaper inbound wan")
            sess.execute("shaper inbound wan enable")
            sess.execute("shaper inbound wan0 enable")
            sess.execute("shaper inbound wan1 enable")
            priority = self.tcPriority[:4] if i == 0 else self.tcPriority[4:]
            for j, bw in enumerate(self.tcMaxBw[:4]):
                sess.execute("shaper inbound wan0 traffic-class %s max-bandwidth %s" % (self.tc[j], bw))
                sess.execute("shaper inbound wan0 traffic-class %s priority %s" % (self.tc[j], priority[j]))
            for j, bw in enumerate(self.tcMaxBw[4:]):
                sess.execute("shaper inbound wan1 traffic-class %s max-bandwidth %s" % (self.tc[j], bw))
                sess.execute("shaper inbound wan1 traffic-class %s priority %s" % (self.tc[j], priority[j]))
            sess.execute("show shaper configured")

        # Config application group
        self.step.genStep('Config Application Groups.')
        for i, sess in enumerate(self.spsessions):
            if self.beyond818:
                pass
            else:
                self.step.genStep('Get original application groups.')
                appGroups = applianceGet(RestURL.USER_APP_GROUPS, other_app='no' if i == 0 else 'yes')
                self.orig_uda_groups.append(copy.deepcopy(appGroups))
                self.step.genInfo('Original application groups: %s' % str(appGroups))
                # Post modified user defined application groups.
                for j, group in enumerate(self.apps):
                    self.modAppGroups["data"][group] = {}
                    for app in self.uda[j]:
                        self.modAppGroups["data"][group][app] = app
                self.step.genInfo('Modify application groups: %s' % str(self.modAppGroups))
                ret = appliancePost(RestURL.USER_APP_GROUPS, self.modAppGroups, other_app='no' if i == 0 else 'yes')
                self.step.genStep('Post modify application groups: %s' % ret)
                self.step.genInfo(ret)
            sess.execute("show application-group")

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

        # Set outgoing interface  "eth1 20000000 20000000 0 0"
        cfgWanDelayLoss(self.wanemsession0, "20000000 20000000 0 0", "20000000 20000000 0 0")

        # Send 4 simultaneous flows on one shaper for long enough to see max data rate data on server side
        self.step.genStep('Send 4 simultaneous flows on ports: %s.' % self.ports[::2])
        sendTrafficsOnPortsByTcpPerf(self.tgs[0],self.tgs[1],self.ports[::2],self.bRate,self.fTime,self.bCount,0)
        self.step.genInfo("%s seconds delay, Traffic Check Now" % self.tTime)
        time.sleep(int(self.tTime))

        # Verify the level never goes over 20kbps
        self.__verifyDataRates(self.ports[::2])
        # verify no loss
        self.__verifyNoLoss()

        # Kick off 4 more flows
        self.step.genStep('Kick off 4 more flows on ports: %s.' % self.ports[1:8:2])
        sendTrafficsOnPortsByTcpPerf(self.tgs[0],self.tgs[1],self.ports[1:8:2],self.bRate,self.fTime,self.bCount,0)
        self.step.genInfo("%s seconds delay, Traffic Check Now" % self.tTime)
        time.sleep(int(self.tTime))

        # Verify the level never goes over 20kbps
        self.__verifyDataRates(self.ports[1:8:2])
        # verify no loss
        self.__verifyNoLoss()

    def __verifyDataRates(self, ports):
        # Get traffic stats
        traffic_stats = getTcpPerfStats(self.tgs[0], ports)
        self.step.genInfo('getTcpPerfStats: %s' % traffic_stats)
        # Verify traffic class data rates should accord with the allocation.
        self.step.genStep('Verify the level never goes over 20kbps')
        for num, fs in enumerate(traffic_stats):
            txAve = self.getTxAve(fs)
            self.step.genInfo("Flow Port: %s, TX_Ave: %s, Max_Bw: %s" % (ports[num], txAve, self.mxd))
            assert_true(txAve <= self.mxd)

    def __verifyNoLoss(self):
        # Cat /proc/kwanem/stats_adaptors interface should not see any loss.
        self.step.genStep("Cat /proc/kwanem/stats_adaptors interface should not see any loss")
        output = self.wanemsession0.execute("cat /proc/kwanem/stats_adapters")
        self.step.genStep("Cat /proc/kwanem/stats_adaptors: %s" % output)
        lines = output.split("\r\n")
        lines_count = len(lines)
        for i in range(lines_count):
            if lines[i].strip() == "eth1":
                eth_in = lines[i].strip()
                eth_out = lines[i + 1].strip()
                self.step.genStep('Matched eth1 in: "%s"' % eth_in)
                self.step.genStep('Matched eth1 out: "%s"' % eth_out)
                # Verify eth1 in/out Dropped pkts/bytes are 0
                self.step.genStep("eth1 In Dropped pkts: %s, bytes: %s" % (eth_in.split()[-2], eth_in.split()[-1]))
                self.step.genStep("eth1 Out Dropped pkts: %s, bytes: %s" % (eth_out.split()[-2], eth_out.split()[-1]))
                assert_equal(int(eth_in.split()[-2]), 0)
                assert_equal(int(eth_in.split()[-1]), 0)
                assert_equal(int(eth_out.split()[-2]), 0)
                assert_equal(int(eth_out.split()[-1]), 0)
                break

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
            for i,sess in enumerate(self.spsessions):
                if self.orig_uda_groups:
                    self.modAppGroups["data"] = {}
                    self.modAppGroups["data"] = self.orig_uda_groups[i]
                    ret = appliancePost(RestURL.USER_APP_GROUPS,self.modAppGroups,other_app='no' if i == 0 else 'yes')
                    self.step.genInfo(ret)
                sess.execute("no shaper inbound wan1")
                sess.execute("no shaper inbound wan0")
                sess.execute("no shaper inbound wan")
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass