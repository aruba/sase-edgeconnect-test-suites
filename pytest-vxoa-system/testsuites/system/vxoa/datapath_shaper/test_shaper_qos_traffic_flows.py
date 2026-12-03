import pytest
from api.common.apmgm_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_qos_traffic_flows
]
class TestShaperQosTrafficFlows(TestCase):
    """
    Verify QoS Shaper using traffic flows.
    author: ekundel
    Testlink: vxoa-3053
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.orig_shaper = self.__getShaper()
        self.max_bw = int(applianceGet(RestURL.SHAPERS)['wan']['max_bw'])
        
    def __getShaper(self):
        response = self.spsessions[0].execute("show shaper configured")
        shaper = re.findall(r'^\s+[1-9].*', response, re.M)
        shaper = [x.split() for x in shaper]
        for tc in shaper:
            if len(tc) == 7:
                tc.pop(1)
        self.step.genInfo("Current shaper: %s." % shaper)
        return shaper
    
    def __configShaper(self, tc):
        cmd = "shaper outbound wan traffic-class %s " % tc[0]
        printCliError(self.spsessions[0].execute(cmd + "priority %s" % tc[1]))
        printCliError(self.spsessions[0].execute(cmd + "min-bandwidth %s" % tc[2]))
        printCliError(self.spsessions[0].execute(cmd + "max-bandwidth %s" % tc[3]))
        printCliError(self.spsessions[0].execute(cmd + "excess-weight %s" % tc[4]))
        printCliError(self.spsessions[0].execute(cmd + "max-wait %s" % tc[5]))
        
    def test_ShaperQosTrafficFlows(self):
        fTime =  self.drive_data["flowTime"][0]
        bRate =  self.drive_data["flowRate"][0]
        bCount = self.drive_data["byteCount"][0]
        tTime =  self.drive_data["testTime"][0]
        ports = ['5191','2513','5631','2401']
        apps = ['aol','citrix-ima','pcanywhere','cvs']
        tclass = self.drive_data["tclass"]
        shaper_rules = [self.drive_data["shaper1"],self.drive_data["shaper2"],self.drive_data["shaper3"],self.drive_data["shaper4"]]
        low_tollerance = float(self.drive_data["shapeTolerance"][0])
        high_tollerance = float(self.drive_data["shapeTolerance"][1])
        
        self.step.genStep("Erase Network Memory")
        for sess in self.spsessions:
            printCliError(sess.execute('system network-memory erase'))

        # On both appliances, clear all rules and add a new rule with "Set Actions-Destination" column as "gms_SEL4-VX1000A_SEL4-VX1000B"
        self.step.genStep("Configure Route Policies")
        resetTunnel(self.spsessions, self.sps)
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script']
            lines = script.splitlines()
            for line in lines:
                line = line.strip('\r')
                # system router rtr4 ip <redacted-ip> outbound-max-bw 2000
                if ('system router' in line or 'system mode' in line) and 'outbound-max-bw' in line:
                    command_Array = line.split(' ')
                    command_Array[-1] = str(self.max_bw)
                    logging.info("Execute command: %s." % ' '.join(command_Array))
                    sess.execute(' '.join(command_Array))

            deleteRoutePolicies(sess)
            tunnel = getTunnelInfo(sess)['name']
            printCliError(sess.execute("route-map map1 10 match protocol ip any any"))
            printCliError(sess.execute("route-map map1 10 set tunnel %s" % tunnel))
        
        # Configure the first 4 traffic classes with below values
        # default,1,20,100,100,100
        # real-time,1,40,100,100,100
        # interactive,1,30,100,100,100
        # best-effort,1,10,100,100,100
        self.step.genStep("Configure Shaper")
        for shaper in shaper_rules:
            self.__configShaper(shaper)
        sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.step.genInfo('Get spa version: %s' % sp_version)
        if sp_version > 814 or sp_version == 0:
            shl = [float(x[3])*self.max_bw/100 for x in self.__getShaper()[0:4]]
        else:
            shl = [float(x[2]) * self.max_bw/100 for x in self.__getShaper()[0:4]]
        self.step.genInfo("Shaper Bandwidth: %s" % shl)
        
        self.step.genStep("Configure QoS Policies")
        for sess in self.spsessions:
            deleteQoSPolicies(sess)
        for i, app_tc in enumerate(zip(apps,tclass)):
            if app_tc[1] == tclass[0]:
                continue
            printCliError(self.spsessions[0].execute("qos-map map1 %s match protocol ip any any app %s" % (i+1, app_tc[0])))
            printCliError(self.spsessions[0].execute("qos-map map1 %s set traffic-class %s" % (i+1, app_tc[1])))
            if app_tc[1] == tclass[3]:
                printCliError(self.spsessions[0].execute("qos-map map1 %s match protocol ip any any app %s dscp be" % (i+1, app_tc[0])))
        
        self.step.genStep("Start multi flow Tcpperf traffic")
        self.step.genInfo("Server: %s, Client: %s, Port: %s, Rate: %s, Duration: %s, ByteCount: %s" % (self.tgs[1]['mgmt_addr'], self.tgs[0]['mgmt_addr'], ports, bRate, fTime, bCount))
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports, bRate, fTime, bCount, 0)
        self.step.genInfo("%s seconds delay, Traffic Check Now" % tTime)
        time.sleep(int(tTime))
        
        self.step.genStep("Stop traffic and get Tcpperf Stats")
        abortSendTrafficsByTcpPerf(self.tgs[0], self.tgs[1])
        traffic_stats = getTcpPerfStats(self.tgs[1], ports)
        flow_tag = True
        for num, fs in enumerate(traffic_stats):
            txAve = self.__getTxAve(fs)
            self.step.genInfo("Flow Port: %s, TX_Ave: %s, Shaper: %s" % (ports[num], txAve, shl[num]))
            if txAve < float(shl[num])*low_tollerance or txAve > float(shl[num])*high_tollerance:
                flow_tag = False
        assert_true(flow_tag)
        
    def __getTxAve(self, stats, offset=10):
        retList = stats.split('\r\n')
        retVal = 0
        cnt = 0
        aCnt = 0
        sumTx = 0
        for rt in retList: 
            if re.search('^ ',rt) and len(rt) > 1:
                if "Time" in rt:
                    continue
                if cnt > offset: # don't use the 1st 10 values
                    sumTx = sumTx + int(rt.split()[4])
                    aCnt += 1
                cnt += 1
        if aCnt:
            retVal = sumTx/aCnt
        return retVal
        
    def tearDown(self):
        try:
            self.step.genStep("Cleanup")
            clearAllTgInfos(self.tgs)
            for sess in self.spsessions:
                deleteQoSPolicies(sess)
                deleteRoutePolicies(sess)
            for tc in self.orig_shaper[0:4]:
                self.__configShaper(tc)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            list(map(lambda x: x.close(), self.spsessions))
