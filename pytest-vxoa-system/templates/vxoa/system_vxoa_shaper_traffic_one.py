from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import copy

class SystemVxoaShaperTrafficOne(FlowsHelpers,object):
    """
    Steps of this template:
    1. Create one tunnel on spa/spb with wan
    2. Config shaper inbound wan on spa
    3. Config user define application groups on spa
    4. Config route policies on spa
    5. Config qos policies on spa
    6. Send flows from tgb to tga
    7. Verify traffic class data rate on spa
    8. Restore appliance.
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
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.max_bw = int(applianceGet(RestURL.SCALARS)['maxWanBandwidth'])
        self.spa_wan = self.tb_para['SP1_APPIP']
        self.spb_wan = self.tb_para['SP2_APPIP']
        self.tunnels = [[self.spa_wan,self.spb_wan]]
        self.bRate = self.max_bw * 1000
        self.bCount = 10000000000000
        self.fTime = 180
        self.tTime = 120

        self.apps = None
        self.uda = None
        self.ports = None
        self.tc = None
        self.tcName = None
        self.tcBw = None
        self.expBw = None
        self.modBw = None
        self.expModBw = None
        self.routeMap = None
        self.qosMap = None
        self.orig_uda_groups = None
        self.orig_deployment = None
        # True/False case sensitive in REST APIs POST;
        self.modAppGroups = {"data":{},"options":{"delDependent":"true","merge":"false"}}
        self.flow_numbers = 1
        self.reboot_required = False
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.init()
        if self.reboot_required: self.skip_errors = True
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")


    def __configTunnel(self):
        # On both appliances spa and spb, create tunnel for wan
        deleteTunnel(self.spsessions)
        self.step.genStep("On both appliances spa and spb, create tunnel for wan")
        for i, sess in enumerate(self.spsessions):
            a0 = self.spa_wan if i == 0 else self.spb_wan
            b0 = self.spb_wan if i == 0 else self.spa_wan
            sess.execute("interface tunnel tunnel_1 create %s %s 32 auto gre" % (a0, b0))
            sess.execute("interface tunnel tunnel_1 ipsec enable")
            sess.execute("interface tunnel tunnel_1 admin up")
        # Tunnels are created and up/active
        self.step.genStep("Verify tunnels are created and up/active.")
        self.verifyTunnelsUpCount(self.spsessions, 1, loops=10, interval=15, passthroughinclude=False)

        '''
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
        '''

    def __enableShaperAndConfigTCMaxBandwidth(self):
        # Config shaper inbound wan
        self.step.genStep("On spa, enable shaper inbound wan, set 4 traffic class max BandWidth to: %s" % self.tcBw)
        self.spsessions[0].execute("no shaper inbound wan")
        self.spsessions[0].execute("shaper inbound wan enable")
        self.spsessions[0].execute("shaper inbound wan max-bandwidth %s"%(self.max_bw))
        shaper_inbound_tc = 'shaper inbound wan traffic-class'
        for i, bw in enumerate(self.tcBw):
            self.spsessions[0].execute("%s %s min-bandwidth %s" % (shaper_inbound_tc, self.tc[i], 0))
            self.spsessions[0].execute("%s %s max-bandwidth %s" % (shaper_inbound_tc, self.tc[i], bw))
            # config min-bandwidth and traffic class name when test 10 flows
            if self.tcName and i >= 4:
                self.spsessions[0].execute("traffic-class %s name %s" % (i+1, self.tcName[i]))
        self.spsessions[0].execute("show shaper configured")

    def __configUserDefinedAppGroups(self):
        if self.beyond818:
            pass
        else:
            # Get original application groups.
            self.step.genStep('Get original application groups.')
            appGroups = applianceGet(RestURL.USER_APP_GROUPS)
            self.orig_uda_groups = copy.deepcopy(appGroups)
            self.step.genInfo('Original application groups: %s' % str(appGroups))
            # Post modified user defined application groups.
            for i, group in enumerate(self.apps):
                self.modAppGroups["data"][group] = {}
                for app in self.uda[i]:
                    self.modAppGroups["data"][group][app] = app
            self.step.genInfo('Modify application groups: %s' % str(self.modAppGroups))
            ret = appliancePost(RestURL.USER_APP_GROUPS, self.modAppGroups)
            self.step.genStep('Post modify application groups: %s' % ret)
            self.step.genInfo(ret)
        self.spsessions[0].execute("show application-group")

    def __configRoutePolicies(self):
        # Delete old Route Policies on spa
        self.step.genStep('Delete all Route Policies on spa.')
        deleteRoutePolicies(self.spsessions[0])
        # Get spa version
        sp_version = getApplianceVersion(self.spsessions[0])
        self.step.genStep('Get spa version: %s' % sp_version)
        # Add new Route Policies on spa
        self.step.genStep('Add new Route Policies on spa')
        for rp in self.routeMap:
            route_idx = 'route-map map1 %s ' % rp[0]
            if sp_version == '8.0':
                route_mat = "match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any" % rp[1]
            else:
                #route_mat = "match matchstr application:%s" % rp[1]
                route_mat = "match matchstr app_group:%s" % rp[1]
            route_dst = 'set %s ' % rp[2]
            route_fb = "if-down %s" % rp[3] if rp[3] else ""
            self.spsessions[0].execute(route_idx + 'comment ""')
            self.spsessions[0].execute(route_idx + route_mat)
            self.spsessions[0].execute(route_idx + route_dst + route_fb)
            self.spsessions[0].execute(route_idx + route_dst + route_fb)
        self.spsessions[0].execute('show route-map map1')

    def __configQosPolicies(self):
        # Delete old Qos Policies on spa
        self.step.genStep('Delete all Qos Policies on spa.')
        deleteQoSPolicies(self.spsessions[0])
        # Get spa version
        sp_version = getApplianceVersion(self.spsessions[0])
        self.step.genStep('Get spa version: %s' % sp_version)
        # Add new Qos Policies on spa
        self.step.genStep('Add new Qos Policies on spa')
        for qos in self.qosMap:
            qos_idx = 'qos-map map1 %s ' % qos[0]
            if sp_version == '8.0':
                qos_mat = "match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any" % qos[1]
            else:
                qos_mat = "match matchstr application:%s" % qos[1]
            qos_tc = "set traffic-class %s lan-qos trust-lan wan-qos trust-lan" % qos[2]
            self.spsessions[0].execute(qos_idx + 'comment ""')
            self.spsessions[0].execute(qos_idx + qos_mat)
            self.spsessions[0].execute(qos_idx + qos_tc)
        self.spsessions[0].execute('show qos-map map1')

    def reboot(self):
        self.step.genStep("Reboot spa to clean traffic stats")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        assert_true(session.waitForAppliancesToReboot([self.spsessions[0]]))
        self.spsessions[0].close()
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)

    def __systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def sendFlows(self):
        self.step.genStep('Use tcpperf to send traffic from tgb to tga through ports %s.' % self.ports)
        sendTrafficsOnPortsByTcpPerf(
            server_tg_infos = self.tgs[0],
            client_tg_infos = self.tgs[1],
            ports = self.ports,
            bw = self.bRate,
            duration = self.fTime,
            endByte = self.bCount,
            optimized = 0,
            tcpwindow = None,
            number = self.flow_numbers
        )
        self.step.genInfo("%s seconds delay, Traffic Check Now" % self.tTime)
        time.sleep(int(self.tTime))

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

    def __verifyFlowsDataRates(self):
        # Get traffic stats
        traffic_stats = getTcpPerfStats(self.tgs[0], self.ports)
        #self.step.genInfo('getTcpPerfStats: %s' % traffic_stats)
        # Verify traffic class data rates should accord with the allocation.
        self.step.genStep('Verify the correct traffic class data rates are: %s' % self.expBw)
        act_bws = []
        for num, fs in enumerate(traffic_stats):
            txAve = self.getTxAve(fs)
            act_bws.append(txAve)
            exp_bw = (self.max_bw * self.expBw[num]) / 100
            self.step.genInfo("Flow Port: %s, TX_Ave: %s, Max_Bw: %s" % (self.ports[num], txAve, exp_bw))
            assert_true(act_bws[num] <= exp_bw)

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def systemVxoaShaperTrafficOne(self):
        self.step.genStep("Shaper Traffic One Start.")
        # Erase system network memory
        self.__systemNetworkMemoryErase()
        # config tunnels
        self.__configTunnel()
        #config subnet
        self.__enableLocalSubnets()

        # config shaper
        self.__enableShaperAndConfigTCMaxBandwidth()
        # config user define application group
        if self.uda:
            self.__configUserDefinedAppGroups()
        # config route policies
        self.__configRoutePolicies()
        # config qos policies
        self.__configQosPolicies()
        # reboot appliance
        if self.reboot_required:
            self.reboot()
            # regain appliance session
            self.spsessions[0] = ApplianceSession(self.sps[0])
        # send flows
        self.sendFlows()
        # verify flows data rates
        self.__verifyFlowsDataRates()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByTcpPerf(self.tgs[0], self.tgs[1])
            if self.orig_uda_groups:
                self.modAppGroups["data"] = {}
                self.modAppGroups["data"] = self.orig_uda_groups
                ret = appliancePost(RestURL.USER_APP_GROUPS, self.modAppGroups)
                self.step.genInfo(ret)
            if self.orig_deployment:
                ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deployment)
                self.step.genInfo(ret)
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