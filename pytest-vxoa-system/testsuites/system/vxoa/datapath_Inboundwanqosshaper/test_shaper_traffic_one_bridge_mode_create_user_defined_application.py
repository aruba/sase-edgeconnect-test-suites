import pytest
from api.common.apmgm_dependency import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneCreateUserDefinedApplicationInBridgeMode
]
class TestShaperTrafficOneCreateUserDefinedApplicationInBridgeMode(TestCase):
    """
    vxoa-3370:Shapper Traffic 1 interface - Create a user defined application,in bridge mode.
    Create a user defined application and add a QOS rule to use the UDA use the QOS policy in a shaper TC,
    verify the shaper can shape the UDA TC
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.max_bw = int(applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW'])
        self.spa_wan = self.tb_para['SP1_APPIP']
        self.spb_wan = self.tb_para['SP2_APPIP']
        self.tunnels = [[self.spa_wan, self.spb_wan]]
        self.bRate = self.max_bw * 1000
        self.bCount = 10000000000000
        self.fTime = 180
        self.tTime = 120

        self.apps = ['uda10', 'uda20', 'uda30', 'uda40']
        self.ports = [5191, 4443, 1503, 2513]
        self.uda = [
            [10, self.apps[0], 'tcp', '0.0.0.0/0', self.ports[0], '0.0.0.0/0', self.ports[0], 'any', 'any'],
            [20, self.apps[1], 'tcp', '0.0.0.0/0', self.ports[1], '0.0.0.0/0', self.ports[1], 'any', 'any'],
            [30, self.apps[2], 'tcp', '0.0.0.0/0', self.ports[2], '0.0.0.0/0', self.ports[2], 'any', 'any'],
            [40, self.apps[3], 'tcp', '0.0.0.0/0', self.ports[3], '0.0.0.0/0', self.ports[3], 'any', 'any']
        ]
        self.tc = [1, 2, 3, 4]
        self.tcBw = [40, 30, 20, 10]
        self.expBw = [40, 30, 20, 10]
        self.routeMap = [
            [10, self.apps[0], 'tunnel tunnel_1', 'pass-through'],
            [20, self.apps[1], 'tunnel tunnel_1', 'pass-through'],
            [30, self.apps[2], 'tunnel tunnel_1', 'pass-through'],
            [40, self.apps[3], 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, self.apps[0], 1],
            [20, self.apps[1], 2],
            [30, self.apps[2], 3],
            [40, self.apps[3], 4]
        ]
        self.orig_uda = []
        self.modUserApps = []
        self.udaModel = {"data": {}, "options": {"delDependent": "true", "merge": "false", "templateApply": "false"}}

    def test_ShaperTrafficOneCreateUserDefinedApplicationInBridgeMode(self):
        # Erase system network memory
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        # On both appliances spa and spb, create tunnel for wan
        deleteTunnel(self.spsessions)
        self.step.genStep("On both appliances spa and spb, create tunnel for wan")
        for i, sess in enumerate(self.spsessions):
            a0 = self.spa_wan if i == 0 else self.spb_wan
            b0 = self.spb_wan if i == 0 else self.spa_wan
            sess.execute("interface tunnel tunnel_1 create %s %s 32 auto gre" % (a0, b0))
            sess.execute("interface tunnel tunnel_1 admin up")
            sess.execute("interface tunnel tunnel_1 ipsec enable")
        # Tunnels are created and up/active
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in self.spsessions:
            count = 0
            for i in range(10):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == 1:
                    break
                time.sleep(10)
            assert_equal(count, 1)

        # Config shaper inbound wan
        for sess in self.spsessions:
            self.step.genStep("Enable shaper inbound wan, set 4 traffic classes max BandWidth: %s" % self.tcBw)
            sess.execute("no shaper inbound wan")
            sess.execute("shaper inbound wan enable")
            for i, bw in enumerate(self.tcBw):
                sess.execute("shaper inbound wan traffic-class %s max-bandwidth %s" % (self.tc[i], bw))
            sess.execute("show shaper configured")

        # Config User Defined Application
        for i,sess in enumerate(self.spsessions):
            other_app = 'no' if i == 0 else 'yes'

            if compareApplianceVersion(self.spsessions[0],'8.1.8'):
                for row in self.uda:
                    udaData = {"appType": 6, "id": row[0], "name": row[1], "description": "", "confidence": 100,
                               "disabled": "false","protocol": row[2], "either_port": "", "src_port": row[4], "dst_port": row[6],
                               "either_ip": "","src_ip": "", "dst_ip": "", "either_dns": "", "src_dns": "", "dst_dns": "",
                               "either_geo": "","src_geo": "", "dst_geo": "", "either_service": "", "src_service": "", "dst_service": "",
                               "vlan": "","dscp": ""}
                    postGmsRestSession('applicationDefinition/compoundClassification?id=%s' % (row[0]), udaData)
            else:
                self.step.genStep('Get original user defined application.')
                userApps = applianceGet(RestURL.USER_APPS, other_app)
                self.orig_uda.append(copy.deepcopy(userApps))
                self.step.genInfo('Original user defined application: %s' % str(userApps))

                # Post modified user defined application groups.
                udaData = self.udaModel;
                for row in self.uda:
                    udaData["data"][str(row[0])] = {
                        "self": row[0],
                        "name": row[1],
                        "proto": row[2],
                        "src_ip_range": row[3],
                        "src_port_range": row[4],
                        "dst_ip_range": row[5],
                        "dst_port_range": row[6],
                        "dscp": row[7],
                        "vlan": row[8],
                        "id": 0,
                        "ipver": "ipv4"
                    }

                self.modUserApps.append(udaData)
                self.step.genInfo('Modify application groups: %s' % str(udaData))
                ret = appliancePost(RestURL.USER_APPS, udaData, other_app)
                self.step.genStep('Post modify user defined application: %s' % ret)
                self.step.genInfo(ret)

            sess.execute("show application")

        # Delete old Route Policies and config new Route Policies
        for sess in self.spsessions:
            self.step.genStep('Delete all Route Policies.')
            deleteRoutePolicies(sess)
            sp_version = getApplianceVersion(sess)
            self.step.genStep('Get appliance version: %s' % sp_version)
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
            sess.execute('show route-map map1')

        # Delete old Qos Policies and config new Qos Policies
        for sess in self.spsessions:
            self.step.genStep('Delete all Qos Policies.')
            deleteQoSPolicies(sess)
            sp_version = getApplianceVersion(sess)
            self.step.genStep('Get appliance version: %s' % sp_version)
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
            sess.execute('show qos-map map1')

        # Reboot Appliance
        self.step.genStep("Reboot appliances to clean traffic stats")
        for sess in self.spsessions:
            sess.execute("write memory")
            sess.execute("reboot")
            assert_true(session.waitForAppliancesToReboot([sess]))
            sess.close()
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
        # Regain appliances session
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.spsessions[1] = ApplianceSession(self.sps[1])

        # Send flows
        self.step.genStep('Use tcpperf to send traffic from tgb to tga through ports %s.' % self.ports)
        sendTrafficsOnPortsByTcpPerf(self.tgs[0],self.tgs[1],self.ports,self.bRate,self.fTime,self.bCount,0)
        self.step.genInfo("%s seconds delay, Traffic Check Now" % self.tTime)
        time.sleep(int(self.tTime))

        # Get traffic stats
        traffic_stats = getTcpPerfStats(self.tgs[0], self.ports)
        self.step.genInfo('getTcpPerfStats: %s' % traffic_stats)
        # Verify traffic class data rates should accord with the allocation.
        self.step.genStep('Verify the correct traffic class data rates are: %s' % self.expBw)
        for num, fs in enumerate(traffic_stats):
            txAve = self.__getTxAve(fs)
            exp_bw = (self.max_bw * self.expBw[num]) / 100
            self.step.genInfo("Flow Port: %s, TX_Ave: %s, Max_Bw: %s" % (self.ports[num], txAve, exp_bw))
            assert_true(txAve <= exp_bw)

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
            for i,sess in enumerate(self.spsessions):
                other_app = 'no' if i == 0 else 'yes'
                deleteRoutePolicies(sess)
                deleteQoSPolicies(sess)
                if self.orig_uda[i]:
                    self.modUserApps[i]["data"] = self.orig_uda[i]
                    ret = appliancePost(RestURL.USER_APPS, self.modUserApps[i], other_app)
                    self.step.genInfo(ret)

            if compareApplianceVersion(self.spsessions[0], '8.1.8'):
                for row in self.uda:
                    deleteGmsRestSession('applicationDefinition/compoundClassification/%s' % (row[0]))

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