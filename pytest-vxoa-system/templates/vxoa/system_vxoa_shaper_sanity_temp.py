from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import copy
import json

class SystemVxoaShaperSanityTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1. Erase network memory
    2. Set System Bandwidth
    3. Config Tunnels
    4. Config Shapers
    5. Config Route Policies
    6. Config Qos Policies
    7. Send flows from tga to tgb
    8. Verify traffic assigned
    9. Verify traffic classes data rate
    10. Restore Config
    author: jhuang
    """

    #Overload the 'init' method to initialize variable
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.gmsrest = GmsRest()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_wan = self.tb_para['SP1_APPIP']
        self.spb_wan = self.tb_para['SP2_APPIP']
        self.tunnels = [
            [self.spa_wan, self.spb_wan]
        ]
        self.max_bw = int(applianceGet(RestURL.SCALARS)['maxWanBandwidth'])
        self.sys_bw = 1000
        self.boost_bw = None
        self.bRate = self.max_bw * 1000
        self.bCount = 10000000000000
        self.fTime = 150
        self.tTime = 120

        #self.apps = ['yahoo_im']
        #self.ports = [5001]

        self.apps = ['Zoom']
        self.ports = [8801]
        self.shapers = {
            "wan": {
                "inbound": [
                    # [tc, priority, min-bandwidth, max-bandwidth]
                    [1, 4, 0, 10],
                    [2, 1, 0, 50],
                    [3, 2, 0, 30],
                    [4, 3, 0, 10]
                ],
                "outbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 50],
                    [3, 2, 0, 30],
                    [4, 3, 0, 10]
                ]
            }
        }
        self.routeMaps = [
            # [priority, Match Criteria, Destination, Fallback]
            [1000, self.apps[0], 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMaps = [
            # [priority, Match Criteria, Traffic Class]
            [1000, self.apps[0], 2]
        ]
        self.traffic_assigned = [2]
        self.exp_bw = [self.sys_bw * int(self.shapers["wan"]["inbound"][1][-1]) / 100]
        self.beyond941 = compareApplianceVersion(self.spsessions[0], "9.4.1")
        self.init()

    def __systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def __setSystemBandwidth(self, bw):
        self.step.genStep('Set system bandwidth to %s kbps' % bw)
        for sess in self.spsessions:
            sess.execute('system bandwidth wan0 max %s' % bw)

    def setBoostBandwidth(self, bw, switch='enable'):
        self.step.genStep('Set boost bandwidth to %s kbps' % bw)
        for sess in self.spsessions:
            sess.execute('system eclicense boost bandwidth %s' % bw)
            sess.execute('system eclicense boost %s' % switch)

    def __configTunnels(self):
        # On both appliances spa and spb, create tunnel for wan
        deleteTunnel(self.spsessions)
        self.step.genStep("On both appliances spa and spb, create tunnels")
        for i, sess in enumerate(self.spsessions):
            for j,tn in enumerate(self.tunnels):
                a0 = tn[0] if i == 0 else tn[1]
                b0 = tn[1] if i == 0 else tn[0]
                tt = "interface tunnel tunnel_%s" % (j+1)
                sess.execute("%s create %s %s 32 auto gre" % (tt, a0, b0))
                sess.execute("%s admin up" % tt)
        # Tunnels are created and up/active

        self.verifyTunnelsUpCount(self.spsessions, len(self.tunnels), loops=30, interval=15, passthroughinclude=False)

    def configShapers(self, shapers):
        for i,sess in enumerate(self.spsessions):
            sp = 'spa' if i==0 else 'spb'
            self.step.genStep("Config shaper on %s." % sp)
            for name in self.shapers:
                if name != 'wan':
                    sess.execute("no shaper inbound %s" % name)
                self.step.genStep("Enable shaper inbound %s on %s." % (name, sp))
                sess.execute("shaper inbound %s enable" % name)
                for in_b in self.shapers[name]["inbound"]:
                    in_tc = "shaper inbound %s traffic-class %s" % (name,in_b[0])
                    sess.execute("%s priority %s" % (in_tc, in_b[1]),timeout=100)
                    sess.execute("%s min-bandwidth %s" % (in_tc, in_b[2]),timeout=100)
                    sess.execute("%s max-bandwidth %s" % (in_tc, in_b[3]),timeout=100)
                self.step.genStep("Enable shaper outbound %s on %s." % (name, sp))
                sess.execute("shaper outbound %s enable" % name)
                for out_b in self.shapers[name]["outbound"]:
                    out_tc = "shaper outbound wan traffic-class %s" % out_b[0]
                    sess.execute("%s priority %s" % (out_tc, out_b[1]),timeout=100)
                    sess.execute("%s min-bandwidth %s" % (out_tc, out_b[2]),timeout=100)
                    sess.execute("%s max-bandwidth %s" % (out_tc, out_b[3]),timeout=100)
            sess.execute("show shaper configured")

    def __configRoutePolicies(self):
        for i,sess in enumerate(self.spsessions):
            sp = 'spa' if i==0 else 'spb'
            self.step.genStep('Delete all Route Policies on %s.' % sp)
            deleteRoutePolicies(sess)
            sp_version = getApplianceVersion(sess)
            self.step.genStep('Get %s version: %s' % (sp, sp_version))
            self.step.genStep('Add new Route Policies on %s.' % sp)
            for rp in self.routeMaps:
                route_idx = 'route-map map1 %s ' % rp[0]
                if sp_version == '8.0':
                    route_mat = "match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any" % rp[1]
                else:
                    route_mat = "match matchstr application:%s" % rp[1]
                route_dst = 'set %s ' % rp[2]
                route_fb = "if-down %s" % rp[3] if rp[3] else ""
                sess.execute(route_idx + 'comment ""',timeout=100)
                sess.execute(route_idx + route_mat,timeout=100)
                sess.execute(route_idx + route_dst + route_fb,timeout=100)
                sess.execute(route_idx + route_dst + route_fb,timeout=100)
            sess.execute('show route-map map1',timeout=100)

    def __configQosPolicies(self):
        for i,sess in enumerate(self.spsessions):
            sp = 'spa' if i==0 else 'spb'
            self.step.genStep('Delete all Qos Policies on %s.' % sp)
            deleteQoSPolicies(sess)
            sp_version = getApplianceVersion(sess)
            self.step.genStep('Get sp version: %s' % sp_version)
            self.step.genStep('Add new Qos Policies on %s' % sp)
            for qos in self.qosMaps:
                qos_idx = 'qos-map map1 %s ' % qos[0]
                if sp_version == '8.0':
                    qos_mat = "match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any" % qos[1]
                else:
                    qos_mat = "match matchstr application:%s" % qos[1]
                qos_tc = "set traffic-class %s lan-qos trust-lan wan-qos trust-lan" % qos[2]
                sess.execute(qos_idx + 'comment ""',timeout=100)
                sess.execute(qos_idx + qos_mat,timeout=100)
                sess.execute(qos_idx + qos_tc,timeout=100)
            sess.execute('show qos-map map1',timeout=100)

    def __sendFlows(self):
        self.step.genStep('Use tcpperf to send traffic from tga to tgb through ports %s.' % self.ports)
        sendTrafficsOnPortsByTcpPerf(self.tgs[1],self.tgs[0],self.ports,self.bRate,self.fTime,self.bCount,0)
        self.step.genInfo("%s seconds delay, Traffic Check Now" % self.tTime)
        time.sleep(int(self.tTime))

    def verifyTrafficAssigned(self):
        # Verify that traffic is assigned to traffic class 2 by checking flow details
        self.step.genStep('Verify that traffic is assigned to traffic classes: %s' % self.traffic_assigned)
        output = self.spsessions[0].execute("show shaper stats")
        lines = output.split("\r\n")
        lines_count = len(lines)
        for i in range(lines_count):
            if lines[i].strip() == "inbound wan0 shaper":
                ta = self.traffic_assigned[0]
                matched_tc = lines[i + int(ta) + 3].strip()
                self.step.genStep('Matched traffic class %s: "%s"' % (ta, matched_tc))
                # Verify if related traffic class have data
                if self.beyond941:
                    self.step.genStep("Sent pkts: %s, bytes: %s" % (matched_tc.split()[7], matched_tc.split()[8]))
                    assert_true(int(matched_tc.split()[7]) > 0 and int(matched_tc.split()[8]) > 0)
                else:
                    self.step.genStep("Sent pkts: %s, bytes: %s" % (matched_tc.split()[-2], matched_tc.split()[-1]))
                    assert_true(int(matched_tc.split()[-2]) > 0 and int(matched_tc.split()[-1]) > 0)
                break
            if lines[i].strip() == "inbound wan1 shaper":
                ta = self.traffic_assigned[1]
                matched_tc = lines[i + int(ta) + 3].strip()
                self.step.genStep('Matched traffic class %s: "%s"' % (ta, matched_tc))
                # Verify if related traffic class have data
                if self.beyond941:
                    self.step.genStep("Sent pkts: %s, bytes: %s" % (matched_tc.split()[7], matched_tc.split()[8]))
                    assert_true(int(matched_tc.split()[7]) > 0 and int(matched_tc.split()[8]) > 0)
                else:
                    self.step.genStep("Sent pkts: %s, bytes: %s" % (matched_tc.split()[-2], matched_tc.split()[-1]))
                    assert_true(int(matched_tc.split()[-2]) > 0 and int(matched_tc.split()[-1]) > 0)
                break

    def verifyFlowsDataRates(self, offset=10, reverse=0, limit=0):
        # Verify that traffic is distributed as per the assigned weight.
        self.step.genStep('Verify that traffic is distributed as per the assigned weight: %s' % self.exp_bw)
        traffic_stats = getTcpPerfStats(self.tgs[1], self.ports)
        for num, fs in enumerate(traffic_stats):
            txAve = self.__getTxAve(fs, offset, reverse, limit)
            self.step.genInfo("Flow Port: %s, TX_Ave: %s, Max_Bw: %s" % (self.ports[num], txAve, self.exp_bw[num]))
            assert_true(txAve <= self.exp_bw[num] or abs(txAve - self.exp_bw[num]) <= 200)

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

    def systemVxoaShaperSanityTemp(self):
        # Erase network memory
        self.__systemNetworkMemoryErase()
        # Set system bandwidth
        self.__setSystemBandwidth(self.sys_bw)
        # Config Tunnels
        self.__configTunnels()
        # Config Shapers
        self.configShapers(self.shapers)
        # Config Route Policies
        self.__configRoutePolicies()
        # Config Qos Policies
        self.__configQosPolicies()
        # Send Traffic
        self.__sendFlows()
        # Verify traffic assigned to traffic class 2 by checking flow details
        self.verifyTrafficAssigned()
        # Verify that traffic is distributed as per the assigned weight.
        self.verifyFlowsDataRates()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            # remove route/qos policies before reset tunnel
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
                deleteQoSPolicies(sess)
            # reset tunnel will fail if tunnel is in use
            resetTunnel(self.spsessions, self.sps)
            self.__setSystemBandwidth(self.max_bw)
            if self.boost_bw:
                self.setBoostBandwidth(self.boost_bw, 'disable')
            for sess in self.spsessions:
                for name in self.shapers:
                    if name != 'wan':
                        sess.execute("no shaper inbound %s" % name)
                        sess.execute("no shaper outbound %s" % name)
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass