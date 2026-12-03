from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.spirent_helpers import *
from StcPython import StcPython
import pdb


class SystemVxoaSpirentNoTccTemp(SystemVxoaTemp, FlowsHelpers):
    """
    Steps of this template:
    Generate flows using spirent STC API
    author: ekundel
    """

    def init(self):
        self.spAppIndexs = []
        self.tMode = 'udp'
        self.tunnelType = 'Manusl'
        self.frameSize = 1440
        self.frameRate = 100
        self.frameMode = 'FIXED'
        self.rateDelta = 10
        self.biDirectional = 0
        self.rateIntervalTime = 60
        self.pkCoalesce = 1
        self.lossWindowHi = 2000
        self.lossWindowLow = 1000
        self.spServerWan = 'wan1'  # 'wan0'  wan1
        self.spClientWan = 'wan1'  # 'bvi0'
        self.numHosts = 1

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        spAppIndexs = self.drive_data['spAppIndexs']
        self.portList = ['0']
        self.prxAve = [0, 0]
        self.testVal = 0
        self.txIpAddr = None
        self.rxIpAddr = None
        self.gmsrest = GmsRest()
        self.init()
        self.sps = []
        if spAppIndexs[0] != 'none':
            for appId in spAppIndexs:
                self.sps.append(ApMgmGlobals().getApplianceByIndex(appId))
        else:
            self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsess = [ApplianceSession(x) for x in self.sps]

        # Get Model
        mData = applianceGetBySp(RestURL.LICENSE, self.sps[0])
        self.model = mData['model']
        # pdb.set_trace()

        # Create tunnels
        if self.tunnelType == 'Overlay':
            self.step.genStep('Delete existing tunnels and enable option "Automatically establish tunnels".')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.gmsrest.renameInterfaceLabels()
            self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS", type="wan")
            self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="Internet", type="wan")
            self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS", type="wan")
            self._add_Lan_WAN_label(interface="wan1", sp=self.sps[1], lable="Internet", type="wan")
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

            # Get applaices nepk
            self.nepks = []
            for i, sps in enumerate(self.sps):  # only save keys of testbed appliances
                for app in appliances:  # gms reports all applainces
                    if app['hostName'] in sps['name']:
                        self.nepks.append(app['nePk'])
            self.overlayTunnelBuilder()

            self.step.genStep("Wait for 10 secs.")
            time.sleep(10)  # 30
            clientAppIp = self.findApplianceIps(0, self.spClientWan)
            serverAppIp = self.findApplianceIps(1, self.spServerWan)
            if 0:

                self.step.genStep("Verify tunnels are applied by overlay.")
                ipSubnet = None
                tIni, spTuns = self.getOverlayTunnelsRest(0)
                for key, val in spTuns.items():
                    if serverAppIp in val:
                        self.tunnel = key  # use this later to down the tunnel
                        self.alias = val[2]
                        ipSubnet = self.tgClientIp.rsplit('.', 1)[0] + '.0/24'
                        break

                # Set route policies test will fail if subnets only
                self.step.genInfo('route policies')
                pri = 10
                self.setRoutePolicy(0, pri, ipSubnet, self.tunnel)

                # create tunnels and route policy for client side appliance
                tIni, spTuns = self.getOverlayTunnelsRest(1)
                for key, val in spTuns.items():
                    if clientAppIp in val:
                        tunnel = key
                        ipSubnet = self.tgServerIp.rsplit('.', 1)[0] + '.0/24'
                        break
                pri = 10
                self.setRoutePolicy(1, pri, ipSubnet, tunnel)

        else:
            setTunnelsToMultipleSpsByRest(self.sps, 0, self.tMode, self.spClientWan, self.spServerWan)
            setTunnelsToMultipleSpsByRest(self.sps, 1, self.tMode, self.spServerWan, self.spClientWan)
        time.sleep(10)  # wait 20 seconds for flows to reset

        # get tunnel name
        tData0 = applianceGetBySp(RestURL.TUNNELS, self.sps[0])
        for key, value in tData0.items():
            if 'pass-through' not in key and 'default' not in key:
                self.tName0 = key
        tData1 = applianceGetBySp(RestURL.TUNNELS, self.sps[1])
        for key, value in tData1.items():
            if 'pass-through' not in key and 'default' not in key:
                self.tName1 = key

        # set Coalesce
        if self.pkCoalesce:
            self.pkCoalesce = 'On'
            self.spsess[0].execute('interface tunnel %s packet coalesce enable' % self.tName0)
            self.spsess[1].execute('interface tunnel %s packet coalesce enable' % self.tName1)
        else:
            self.pkCoalesce = 'Off'
            self.spsess[0].execute('interface tunnel %s packet coalesce disable' % self.tName0)
            self.spsess[1].execute('interface tunnel %s packet coalesce disable' % self.tName1)
        if self.biDirectional:
            self.testType = 'BiDirectional'
        else:
            self.testType = 'UniDirectional'

        # Subnets
        configLocalSubnetsSharing(self.spsess[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsess[1], status="enable", side='both')

        # Setup Spirent
        self.stc = StcPython()

    def systemVxoaSpirentNoTccTemp(self):
        ######### Step 1 ###############
        self.step.genStep("Spirent config, run traffic and get results")
        self.SpirentInit()
        if self.frameMode == 'FIXED':
            SpirentFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frameSize)
            SpirentFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frameSize)
        elif self.frameMode == 'IMIX':
            SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frame_dist_stream)
            SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frame_dist_stream)
        self.SpirentRunTraffic()
        clearSpirentResults(self.stc, self.port_list)
        loopDelay = 30
        if self.numHosts > 1000:  # spirent reports stats for 100 hosts without jumping hoops
            self.numHosts = 100
            loopDelay = 130
        if self.model == 'ECV':
            self.frameRate = 100

        # Increase rate by 100M til loss then Decrease rate by 25M until no loss then increase rate by 5M til loss
        firstStage = 0  # state variable to indicate that there was traffic loss at increments of 100M
        secondStage = 0  # state variable to indicate that there was traffic at no loss at decrements of 20% initial rate
        thirdStage = 0  # state variable to indicate that there was traffic loss traffic and 5M increments
        fourthStage = 0  # state variable to indicate that there was final no loss traffic at 2M decrements
        initFrameRate = self.frameRate
        firstReduc = self.frameRate / 2
        if firstReduc < 10:
            firstReduc = 10
        secondReduc = self.frameRate / 4
        if secondReduc < 5:
            secondReduc = 5
        cnt = 0

        while cnt < 40 and self.frameRate > 0 and self.frameRate < 1000000000:
            self.step.genInfo("Packet Size: {0}, Frame Rate: {1}, LC: {2}".format(self.frameSize, self.frameRate, cnt))
            time.sleep(self.rateIntervalTime)
            self.getSpirentResults()  # sets self.sList
            # get appliance real time stats
            if 0:  # and self.biDirectional:
                self.getSpApplianceResults(0)
            self.getSpApplianceResults(1)
            if len(self.sList[1]) / self.numHosts > 3:
                dropPkt = self.sList[1][3]
            elif len(self.sList[0]) / self.numHosts > 3:
                dropPkt = self.sList[0][3]
            elif len(self.sList[1]) > 3:
                dropPkt = self.sList[1][3]
            elif len(self.sList[0]) > 3:
                dropPkt = self.sList[0][3]
            else:
                dropPkt = 6
            if not firstStage and not secondStage and not thirdStage and not fourthStage:
                if int(dropPkt) < self.lossWindowHi:
                    self.frameRate = self.frameRate + initFrameRate
                    # if int(dropPkt) > 0 and int(dropPkt) < self.lossWindowLow:
                    #    self.frameRate = self.frameRate - self.rateDelta/2 # or declare 1st stage done
                    #    firstStage = 1
                    #    self.step.genInfo("First stage, increase by %s, done!" % self.frameRate)
                else:
                    self.frameRate = self.frameRate - firstReduc
                    firstStage = 1
                    self.step.genInfo("First stage, increase by %s done" % self.frameRate)
                    cnt = 0  # reset cnt so loop doesn't end before test done
            elif firstStage and not secondStage and not thirdStage and not fourthStage:
                if int(dropPkt) > self.lossWindowLow:
                    self.frameRate = self.frameRate - firstReduc
                    if self.frameRate <= 0:
                        self.frameRate = self.frameRate + secondReduc / 2
                        secondStage = 1
                else:
                    self.frameRate = self.frameRate + secondReduc
                    secondStage = 1
                    self.step.genInfo("Second stage, decrease by %s, done" % self.frameRate)
            elif firstStage and secondStage and not thirdStage and not fourthStage:
                if int(dropPkt) < self.lossWindowLow:
                    self.frameRate = self.frameRate + secondReduc
                    if self.numHosts > 100:
                        thirdStage = 1  # With many hosts can't find ideal max throughput
                else:
                    thirdStage = 1
                    self.frameRate = self.frameRate - secondReduc / 2
                    self.step.genInfo("Third stage, increase by %s, done" % self.frameRate)
            elif firstStage and secondStage and thirdStage and not fourthStage:
                if int(dropPkt) > self.lossWindowLow:
                    self.frameRate = self.frameRate - 2
                    if self.numHosts > 100:
                        fourthStage = 1  # With many hosts can't find ideal max throughput
                else:
                    fourthStage = 1
                    self.step.genInfo("Fourth stage, decrease by 5M, done")
                    self.step.genInfo("Done %s, %s, %s, %s" % (firstStage, secondStage, thirdStage, fourthStage))
                    break
            else:
                break

            if self.frameMode == 'FIXED':
                SpirentFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frameSize)
                SpirentFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frameSize)
            elif self.frameMode == 'IMIX':
                SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frame_dist_stream)
                SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frame_dist_stream)

            time.sleep(loopDelay)  # give time for new TX to settle in
            clearSpirentResults(self.stc, self.port_list)
            cnt += 1

        if self.frameMode == 'IMIX':
            self.frameSize = 'Imix:54:576:1440'  # change here for file file write, only

        # write results to a file and logs
        fName = 'SpirentRxTxData_For_%s.txt' % self.sps[0]['name']
        localTime = datetime.datetime.now()
        msg = localTime.strftime("%Y-%m-%d-%H:%M:%S")
        dFile = open(fName, "a+")
        dFile.write("{0}".format("STC Layer 2,%s,%s,%s,%s Tunnel,Coalesce %s,%s\r" % (
        self.model, self.testType, self.tMode, self.tunnelType, self.pkCoalesce, msg)))
        dFile.write("{0}".format("FrameSize(bytes),LAN RX BPS,LAN RX FPS,DroppedFrames,SpirentRate(Mbps)\r"))
        if len(self.sList[1]) > 3:
            dFile.write("{0}".format("%s Bpf,%s bps ,%s fps,%s frames,%s Mbps\r" % (
            str(self.frameSize), self.sList[1][1], self.sList[1][2], self.sList[1][3], str(self.frameRate))))
        elif len(self.sList[0]) > 3:
            dFile.write("{0}".format("%s Bpf,%s bps ,%s fps,%s frames,%s Mbps\r" % (
            str(self.frameSize), self.sList[0][1], self.sList[0][2], self.sList[0][3], str(self.frameRate))))
        dFile.close()
        self.testVal = 1

    def systemVxoaSpirentNoTccTempOld(self):
        self.step.genStep("Start Traffic Testing")
        if 0:
            for sp in self.sps:
                self.step.genInfo("Reset the flows befor testing")
                aFlows = applianceGetBySp(RestURL.FLOWS, sp)
                self.resetFlowsNotSsh(sp, aFlows['flows'])
            time.sleep(20)  # wait 20 seconds for flows to reset

        ######### Step 1 ###############
        self.step.genStep("Spirent config, run traffic and get results")

        self.SpirentInit()
        if self.frameMode == 'FIXED':
            SpirentFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frameSize)
            SpirentFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frameSize)
        elif self.frameMode == 'IMIX':
            SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frame_dist_stream)
            SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frame_dist_stream)
        self.SpirentRunTraffic()
        clearSpirentResults(self.stc, self.port_list)
        if self.numHosts > 100:  # spirent only reports stats for 100 hosts???
            self.numHosts = 100

        # decrease rate by 100 Meg until no loss
        cnt = 0
        while cnt < 10 and self.frameRate > 0:
            self.step.genInfo("Packet Size: {0}, Frame Rate: {1}, LC: {2}".format(self.frameSize, self.frameRate, cnt))
            time.sleep(30)
            self.getSpirentResults()
            if len(self.sList[1]) / self.numHosts > 3:
                dropPkt = self.sList[1][3]
            elif len(self.sList[0]) / self.numHosts > 3:
                dropPkt = self.sList[0][3]

            if dropPkt > self.lossWindowLow:
                self.frameRate = self.frameRate - 100  # self.rateDelta
                if self.frameRate <= 0:
                    self.frameRate = 50
                if self.frameMode == 'FIXED':
                    SpirentFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frameSize)
                    SpirentFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frameSize)
                elif self.frameMode == 'IMIX':
                    SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frame_dist_stream)
                    SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frame_dist_stream)
                self.clearSpirentResults()
            else:
                self.frameRate = self.frameRate + self.rateDelta
                break
            cnt += 1

            # Increase rate until loss
        noLoss = 0  # state variable to indicate that there was traffic at no loss
        cnt = 0
        while cnt < 30 and self.frameRate > 0:
            self.step.genInfo("Packet Size: {0}, Frame Rate: {1}, LC: {2}".format(self.frameSize, self.frameRate, cnt))
            time.sleep(self.rateIntervalTime)
            self.getSpirentResults()  # sets self.sList
            # get appliance real time stats
            if 0:  # and self.biDirectional:
                self.getSpApplianceResults(0)
            self.getSpApplianceResults(1)
            if self.numHosts > 100:  # spirent only reports stats for 100 hosts???
                self.numHosts = 100
            if len(self.sList[1]) / self.numHosts > 3:
                dropPkt = self.sList[1][3]
            elif len(self.sList[0]) / self.numHosts > 3:
                dropPkt = self.sList[0][3]

            if int(dropPkt) < self.lossWindowHi:  # self.prxAve[1]
                self.frameRate = self.frameRate + self.rateDelta
                if self.frameMode == 'FIXED':
                    SpirentFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frameSize)
                    SpirentFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frameSize)
                elif self.frameMode == 'IMIX':
                    SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frame_dist_stream)
                    SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frame_dist_stream)
                clearSpirentResults(self.stc, self.port_list)
                if not noLoss:  # indicate traffic sent at no loss
                    noLoss = 1
            else:
                self.frameRate = self.frameRate - int(self.rateDelta / 2)
                if not noLoss:  # means 1st traffic was too high
                    self.step.genInfo("Warning initial rate set too high, will lower and start over")
                    self.frameRate = self.frameRate - self.rateDelta
                    cnt -= 1
                else:
                    break
            cnt += 1
            # Decrease rate until no loss
        if self.frameMode == 'FIXED':
            SpirentFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frameSize)
            SpirentFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frameSize)
        elif self.frameMode == 'IMIX':
            SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frame_dist_stream)
            SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frame_dist_stream)
        cnt = 0
        while cnt < 20 and self.frameRate > 0:
            self.step.genInfo("Packet Size: {0}, Frame Rate: {1}".format(self.frameSize, self.frameRate))
            time.sleep(self.rateIntervalTime)
            self.getSpirentResults()
            # get appliance real time stats
            if 0:  # and self.biDirectional:
                self.getSpApplianceResults(0)
            self.getSpApplianceResults(1)

            if len(self.sList[1]) / self.numHosts > 3:
                dropPkt = self.sList[1][3]
            elif len(self.sList[0]) / self.numHosts > 3:
                dropPkt = self.sList[0][3]

            if int(dropPkt) > self.lossWindowLow:  # self.prxAve[1]
                self.frameRate = self.frameRate - int(self.rateDelta / 2)
                if self.frameMode == 'FIXED':
                    SpirentFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frameSize)
                    SpirentFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frameSize)
                elif self.frameMode == 'IMIX':
                    SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frame_dist_stream)
                    SpirentImixFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frame_dist_stream)
                self.clearSpirentResults()
            else:
                break
            cnt += 1

        if self.frameMode == 'IMIX':
            self.frameSize = 'Imix:54:576:1440'  # change here for file file write, only

        # write results to a file and logs
        fName = 'SpirentRxTxData_For_%s.txt' % self.sps[0]['name']
        localTime = datetime.datetime.now()
        msg = localTime.strftime("%Y-%m-%d-%H:%M:%S")
        dFile = open(fName, "a+")
        dFile.write("{0}".format("STC Layer 2,%s,%s,%s,%s Tunnel,Coalesce %s,%s\r" % (
        self.model, self.testType, self.tMode, self.tunnelType, self.pCoalesce, msg)))
        dFile.write("{0}".format("FrameSize(bytes),LAN RX BPS,LAN RX FPS,DroppedFrames,SpirentRate(Mbps)\r"))
        if len(self.sList[1]) > 3:
            dFile.write("{0}".format("%s Bpf,%s bps ,%s fps,%s frames,%s Mbps\r" % (
            str(self.frameSize), self.sList[1][1], self.sList[1][2], self.sList[1][3], str(self.frameRate))))
        elif len(self.sList[0]) > 3:
            dFile.write("{0}".format("%s Bpf,%s bps ,%s fps,%s frames,%s Mbps\r" % (
            str(self.frameSize), self.sList[0][1], self.sList[0][2], self.sList[0][3], str(self.frameRate))))
        dFile.close()

    # get real time stats from appliance
    def getSpApplianceResults(self, app):
        # LRX_BYTES : [[1502487090767973L, 74525748], [1502487091768348L, 80103786], [1502487092770103L, 68390892]]
        lrxData = []
        wrxData = []
        prxData = []
        cnt = 0
        while cnt < 3:
            rtStats = self.realTimeStats(self.sps[app], self.tName1)
            lxa = self.getRtStatElememt(rtStats, 'LRX_BYTES')
            lrxData.append(lxa)
            wrx = self.getRtStatElememt(rtStats, 'WRX_BYTES')
            wrxData.append(wrx)
            prx = self.getRtStatElememt(rtStats, 'POST_LOSS')
            prxData.append(prx)
            time.sleep(2)
            cnt += 1
        lrx = len(lrxData)
        wrx = len(wrxData)
        lrxAve = sum(lrxData) / lrx * 8
        wrxAve = sum(wrxData) / wrx * 8
        prx = len(prxData)
        self.prxAve[app] = sum(prxData) / prx * 8
        self.step.genInfo("LAN RX BPS : %s" % lrxAve)
        self.step.genInfo("WAN RX BPS : %s" % wrxAve)
        self.step.genInfo("POST LOSS BPS : %s" % self.prxAve[app])

        # Real time stats from appliance

    def realTimeStats(self, sp, tunnel="tunnel_1"):
        retDict = {}
        data = {"type": "tunnel", "name": tunnel, "filter": "3"}
        self.step.genInfo("Real Time Stats appliance: {0}: {1}".format(sp['name'], data))
        rtStats = appliancePostBySp(RestURL.REALTIME_STATS, data, sp)
        for key, value in rtStats.items():
            if key == "LRX_BYTES":
                # self.step.genInfo("SP: %s - LRX_BYTES : %s" % (sp['name'], value))
                retDict["LRX_BYTES"] = value
            if key == "POST_LOSS":
                # self.step.genInfo("SP: %s - POST_LOSS : %s" % (sp['name'], value))
                retDict["POST_LOSS"] = value
            if key == "WRX_BYTES":
                # self.step.genInfo("SP: %s - WRX_BYTES : %s" % (sp['name'], value))
                retDict["WRX_BYTES"] = value
        return retDict

        # Parse appliance real time stats from dict

    def getRtStatElememt(self, rtStats, element):
        timeData = []
        byteData = []
        ave = 0
        for key, value in rtStats.items():
            if key == element:  # RX_BYTES
                for tv in value:
                    # print "Time: %s, Bytes: %s" % (tv[0], tv[1])
                    if tv[0] not in timeData:  # only append bytes if unique
                        # print "Appended %s Time: %s, Bytes: %s" % (element, tv[0], tv[1])
                        timeData.append(tv[0])
                        byteData.append(tv[1])

        # average the data        # byte data is per second data
        n = len(byteData)
        s = sum(byteData)
        if n > 0:
            ave = s / n
        return ave

    def SpirentInit(self):
        self.step.genInfo("Spirent test configuration")
        # Get appliance lan port

        # Physical topology
        # testbed.testbed['parameters']{'SPIRENT_A_PORT': '1', 'SPIRENT_B_DP_IP': '<redacted-ip>', 'SPIRENT_A_DP_IP': '<redacted-ip>', 'SPIRENT_A_SLOT': '1', 'SPIRENT_B_PORT': '1', 'SPIRENT_B_SLOT': '1'}
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        self.szChassisIp1 = dict(testbed.testbed['components'])['spirent-tca'][
            'mgmt_addr']  # "<redacted-ip>"  # "<redacted-ip>"
        self.szChassisIp2 = dict(testbed.testbed['components'])['spirent-tcb'][
            'mgmt_addr']  # "<redacted-ip>"  # "<redacted-ip>"
        self.iTxSlot = testbed.testbed['parameters']['SPIRENT_A_SLOT']  # 1
        self.iTxPort = testbed.testbed['parameters']['SPIRENT_A_PORT']  # 1
        self.iRxSlot = testbed.testbed['parameters']['SPIRENT_B_SLOT']  # 1
        self.iRxPort = testbed.testbed['parameters']['SPIRENT_B_PORT']  # 1
        self.txIpAddr = testbed.testbed['parameters']['SPIRENT_A_DP_IP'] if self.txIpAddr == None else self.txIpAddr
        self.rxIpAddr = testbed.testbed['parameters'][
            'SPIRENT_B_DP_IP'] if self.rxIpAddr == None else self.rxIpAddr  # "<redacted-ip>" # "<redacted-ip>"
        sip1 = getInterfaceIp(self.sps[0], 'lan0', mode='ipsec')
        self.txGwIpAddr = sip1['lan0']['ip']
        sip1 = getInterfaceIp(self.sps[1], 'lan0', mode='ipsec')
        self.rxGwIpAddr = sip1['lan0']['ip']
        self.szMacAddrPortA = "00:01:02:03:04:05"
        self.szMacAddrPortB = "22:22:22:22:22:22"

        # Create the root project object
        self.step.genInfo("Creating project ...")
        self.hProject = self.stc.create("project")
        Project_1 = self.hProject

        # Create ports
        self.step.genInfo("Creating ports ...")
        self.hPortTx = self.stc.create("port", under=self.stc.get("system1", "children-project"),
                                       location="//{0}/{1}/{2}".format(self.szChassisIp1, self.iTxSlot, self.iTxPort),
                                       useDefaultHost="False")
        self.hPortRx = self.stc.create("port", under=self.stc.get("system1", "children-project"),
                                       location="//{0}/{1}/{2}".format(self.szChassisIp2, self.iRxSlot, self.iRxPort),
                                       useDefaultHost="False")
        self.port_list = [self.hPortTx, self.hPortRx]

        # Connect to a chassis  May only be required if a physical chassis???
        if 0:
            print(("Connecting %s and %s" % (self.szChassisIp1, self.szChassisIp2)))
            try:
                self.stc.connect(self.szChassisIp1)
                self.stc.connect(self.szChassisIp2)
            finally:
                # Reserve    # Attach ports.
                print(("Reserving {0}/{1}/{2} and {3}/{4}/{5}".format(self.szChassisIp1, self.iTxSlot, self.iTxPort,
                                                                     self.szChassisIp2, self.iRxSlot, self.iRxPort)))
                self.stc.reserve(
                    "{0}/{1}/{2} {3}/{4}/{5}".format(self.szChassisIp1, self.iTxSlot, self.iTxPort, self.szChassisIp2,
                                                     self.iRxSlot, self.iRxPort))

        self.hGenerator1, self.hGenerator2 = generator_spirent(self.stc, self.hPortTx, self.hPortRx)
        EmulatedDevice_1, Ipv4If_3, EthIIIf_3 = emulated_device_spirent(self.stc, self.hProject, self.txIpAddr,
                                                                        self.txGwIpAddr,
                                                                        self.numHosts)  # 'emulatedDevice1'
        EmulatedDevice_2, Ipv4If_4, EthIIIf_4 = emulated_device_spirent(self.stc, self.hProject, self.rxIpAddr,
                                                                        self.rxGwIpAddr,
                                                                        self.numHosts)  # 'emulatedDevice2'

        StreamBlock_1 = stream_block_spirent(self.stc, self.hPortTx, self.txGwIpAddr, 'sbName1', self.frameSize,
                                             self.frameMode)
        StreamBlock_2 = stream_block_spirent(self.stc, self.hPortRx, self.rxGwIpAddr, 'sbName2', self.frameSize,
                                             self.frameMode)
        self.sb_list = [StreamBlock_1, StreamBlock_2]

        # Set up relationships
        self.stc.config(self.hPortTx, **{"AffiliationPort-sources": [EmulatedDevice_1]})
        self.stc.config(self.hPortRx, **{"AffiliationPort-sources": [EmulatedDevice_2]})
        self.stc.config(StreamBlock_1, **{"ExpectedRx-targets": [self.hPortRx, self.hPortTx]})
        self.stc.config(StreamBlock_1, **{"SrcBinding-targets": [Ipv4If_3]})
        self.stc.config(StreamBlock_1, **{"DstBinding-targets": [Ipv4If_4]})
        self.stc.config(StreamBlock_2, **{"ExpectedRx-targets": [self.hPortRx, self.hPortTx]})
        self.stc.config(StreamBlock_2, **{"SrcBinding-targets": [Ipv4If_4]})
        self.stc.config(StreamBlock_2, **{"DstBinding-targets": [Ipv4If_3]})

        self.stc.config(EmulatedDevice_1, **{"TopLevelIf-targets": [Ipv4If_3]})
        self.stc.config(EmulatedDevice_1, **{"PrimaryIf-targets": [Ipv4If_3]})
        self.stc.config(Ipv4If_3, **{"StackedOnEndpoint-targets": [EthIIIf_3]})

        self.stc.config(EmulatedDevice_2, **{"TopLevelIf-targets": [Ipv4If_4]})
        self.stc.config(EmulatedDevice_2, **{"PrimaryIf-targets": [Ipv4If_4]})
        self.stc.config(Ipv4If_4, **{"StackedOnEndpoint-targets": [EthIIIf_4]})

        if self.frameMode == "IMIX":
            self.imix_custom = self.stc.create("FrameLengthDistribution", Name="imix_custom", under=self.hProject)
            self.fr_dist = self.stc.get(self.imix_custom, "children-FrameLengthDistributionSlot")
            self.stc.create("FrameLengthDistributionSlot", FixedFrameLength=54, Weight=7, under=self.imix_custom)  # 72
            self.stc.create("FrameLengthDistributionSlot", FixedFrameLength=576, Weight=4, under=self.imix_custom)
            self.stc.create("FrameLengthDistributionSlot", FixedFrameLength=1440, Weight=1,
                            under=self.imix_custom)  # 1500
            self.frame_dist_stream = {"AffiliationFrameLengthDistribution": self.imix_custom}
            self.stc.config(StreamBlock_1, **self.frame_dist_stream)
            self.stc.config(StreamBlock_2, **self.frame_dist_stream)

        self.step.genInfo("connecting to ports")
        # self.stc.perform("AttachPorts", portList=self.stc.get("system1.project", "children-port"), autoConnect="TRUE")
        self.stc.perform("attachPorts", portList=self.hPortTx, autoConnect="true")
        self.stc.perform("attachPorts", portList=self.hPortRx, autoConnect="true")

        self.step.genInfo("Apply configuration")
        self.stc.apply()

        # Subscribe to realtime results.
        self.step.genInfo("Subscribe to results")
        self.aRes = self.stc.subscribe(Parent=self.hProject, ConfigType="Analyzer", resulttype="AnalyzerPortResults",
                                       filenameprefix="Analyzer_Port_Results")
        self.gRes = self.stc.subscribe(Parent=self.hProject, ConfigType="Generator", resulttype="GeneratorPortResults",
                                       filenameprefix="Generator_Port_Counter", Interval=2)
        self.rds1 = self.stc.subscribe(Parent=self.hProject, resultparent=StreamBlock_1, ConfigType="StreamBlock",
                                       resulttype="RxStreamSummaryResults", filenameprefix="RxStreamResults")
        self.rds2 = self.stc.subscribe(Parent=self.hProject, resultparent=StreamBlock_2, ConfigType="StreamBlock",
                                       resulttype="TxStreamResults", filenameprefix="TxStreamResults")  # self.sb_list

        self.step.genInfo("Save Config")
        self.stc.perform("SaveAsXml", filename="sb.xml")
        # self.stc.perform("saveAsXml", config="system1", Filename="./sb_system.xml")
        self.step.genInfo("Apply configuration")
        self.stc.apply()

    def SpirentRunTraffic(self):

        # Start the analyzer and generator.
        self.step.genInfo("Start Analyzer")
        self.hAnalyzer2 = self.stc.get(self.hPortRx, "children-Analyzer")
        self.hAnalyzer1 = self.stc.get(self.hPortTx, "children-Analyzer")
        self.stc.perform("AnalyzerStart", AnalyzerList=self.hProject)
        self.step.genInfo("Current analyzer state %s" % self.stc.get(self.hAnalyzer1, "state"))
        self.step.genInfo("Current analyzer state %s" % self.stc.get(self.hAnalyzer2, "state"))

        self.stc.perform("ArpNdStart", HandleList=self.hProject)
        time.sleep(3)
        if 0:
            self.stc.perform("GeneratorStart")

        self.step.genInfo("Start Generator")
        if self.biDirectional:
            self.stc.perform("GeneratorStart", GeneratorList=self.hProject)
            self.step.genInfo("Current generator state %s" % self.stc.get(self.hGenerator1, "state"))
            self.step.genInfo("Current generator state %s" % self.stc.get(self.hGenerator2, "state"))
        else:
            self.stc.perform("GeneratorStart", GeneratorList=self.hGenerator1)
            self.step.genInfo("Current generator state %s" % self.stc.get(self.hGenerator1, "state"))

    # Spirent test results
    def getSpirentResults(self):
        # Spirent results
        self.sList = []
        dataList = [self.rds1, self.rds2]
        cnt = 0
        while cnt < 1:
            self.step.genInfo("Spirent flows data")
            for dataSet in dataList:
                # RX [[SP_A port,pps,dropped][SP_B port,pps,dropped] TX [SP_A TX Data, pps][SP_B TX Data, pps]]
                retList = self.getSpirentRtDate(dataSet)
                self.sList.append(retList)
            cnt += 1
        return retList

    def getSpirentRtDate(self, dataSet):
        # Refresh the views. Refresh is applied only on the receiving side to get the real time stats.
        self.stc.perform("RefreshResultViewCommand", ResultDataSet=dataSet)
        retList = []
        #### get the resultHandle and Pagecount
        resultList = self.stc.get(dataSet, "ResultHandleList")
        resultList = resultList.split()

        for result in resultList:
            RX = 0
            if 'rx' in result:
                RxPort = self.stc.get(result, "RxPort")
                DroppedFrameCount = self.stc.get(result, "DroppedFrameCount")
                DroppedFramePercentRate = self.stc.get(result, "DroppedFramePercentRate")
                TotalJitter = self.stc.get(result, "TotalJitter")
                TotalLatency = self.stc.get(result, "TotalLatency")
                RX = 1

            Active = self.stc.get(result, "Active")
            StreamIndex = self.stc.get(result, "StreamIndex")
            FrameCount = self.stc.get(result, "FrameCount")
            FrameRate = self.stc.get(result, "FrameRate")
            BitCount = self.stc.get(result, "BitCount")
            BitRate = self.stc.get(result, "BitRate")
            OctetCount = self.stc.get(result, "OctetCount")
            OctetRate = self.stc.get(result, "OctetRate")
            # self.step.genInfo("Data Set : %s" % dataSet)
            if RX:
                if self.numHosts < 10:
                    self.step.genInfo("RX Port : %s" % RxPort)
                    self.step.genInfo("RX Bit Rate: %s" % BitRate)
                    self.step.genInfo("Droped Frame Count: %s" % DroppedFrameCount)
                # rxBitRate = BitRate
                retList.append(RxPort)
                retList.append(BitRate)
                retList.append(FrameRate)
                retList.append(DroppedFrameCount)
            else:
                if self.numHosts < 10:
                    self.step.genInfo("TX Bit Rate: %s, Frame Rate: %s" % (BitRate, self.frameRate))
                # txBitRate = BitRate
                retList.append('TX Data')
                retList.append(BitRate)
                retList.append(FrameRate)
        return retList

    def overlayTunnelBuilder(self):
        self.exp_down_action = 'drop'
        self.lbp = 2
        down_action = {'pass-through': 1, 'pass-through-unshaped': 2, 'drop': 3}
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Down Action set as '%s' and apply it to appliances." % (
        ol, self.exp_down_action))
        self.gmsrest.renameInterfaceLabels()
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]},
                "brownoutThresholds": {"loss": 10, "latency": 10, "jitter": 10},
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]],
                                         wan_labels[self.drive_data['wan_labels'][1]]], "backup": []},
                "bondingPolicy": self.lbp, "crossConnect": False, "useBackupOnBrownout": False, "trafficClass": "1",
                "tunnelUsagePolicy": {"1": {"condition": 1, "links": ["1-1", "2-2"]},
                                      "2": {"condition": 2, "links": ["1-1", "2-2"]}},
                "boostTraffic": False, "overlayFallbackOption": down_action[self.exp_down_action]}

        self.ol_id = self.gmsrest.addOverlay(data)
        logger.info("Apply overlays")
        for nepk in self.nepks:
            self.gmsrest.addApplyOverlays(nepk, self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        # self.verifyTunnelsUpCount(self.spsess, max_tun)
        self.step.genStep("Enable option 'Automatically include local subnets'.")
        list(map(lambda x: x.execute("system auto-subnet add-local enable"), self.spsess))
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

    def getOverlayTunnelsRest(self, spApp):
        tunData = {}
        ipList = []
        retVal = 0
        restData = applianceGetBySp(RestURL.TUNNELS, self.sps[spApp])
        for key, value in restData.items():
            if 'tunnel_1' in key:
                ipList.append(value["source"])
                ipList.append(value["destination"])
                ipList.append(value["alias"])
                tunData[key] = ipList
                ipList = []
                retVal += 1
            if 'tunnel_2' in key:
                ipList.append(value["source"])
                ipList.append(value["destination"])
                ipList.append(value["alias"])
                tunData[key] = ipList
                ipList = []
                retVal += 1
            if 'default' not in key and 'pass-through' not in key:
                ipList.append(value["source"])
                ipList.append(value["destination"])
                ipList.append(value["alias"])
                tunData[key] = ipList
                ipList = []
                retVal += 1
            print("key: %s, Value:%s" % (key, value))
        return retVal, tunData

    def findApplianceIps(self, sp, ifName):
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[sp])
        ipData = 0
        for key, vals in restData.items():
            if key == "modeIfs":
                for val in vals:
                    if val["ifName"] == ifName:  #
                        ipData = val["applianceIPs"][0]["ip"]
                        break
            if ipData: break
        return ipData

    def setRoutePolicy(self, sp, pri, ipSubnet, tunnel, mode=1):
        if not mode:
            self.spsess[sp].execute("no route-map map1 %s" % pri)
        else:
            self.spsess[sp].execute("route-map map1 %s match matchstr dst_ip:%s" % (pri, ipSubnet))
            self.spsess[sp].execute("route-map map1 %s set tunnel %s if-down pass-through" % (pri, tunnel))

    def resetFlowsNotSsh(self, sp, flowList):
        rList = []
        for flow in flowList:
            if flow[3] != 'ssh':
                rList.append(flow[0])
        data = {"spIds": rList}
        self.step.genInfo("Reset these {0} flows: {1}".format(sp['name'], data))
        appliancePostBySp(RestURL.FLOW_RESET, data, sp)

    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            logger.info("****** Test Cleanup ******")
            self.step.genInfo("Stop Spirent flows")
            self.stc.perform("GeneratorStop", GeneratorList='project1')

            # Release ports.
            print("Releasing ports ...")
            self.stc.release(
                "{0}/{1}/{2} {3}/{4}/{5}".format(self.szChassisIp1, self.iTxSlot, self.iTxPort, self.szChassisIp2,
                                                 self.iRxSlot, self.iRxPort))

            # Disconnect from a chassis
            print("Disconnect from the chassis ...")
            self.stc.disconnect(self.szChassisIp1)
            self.stc.disconnect(self.szChassisIp2)

            # Delete configuration
            print("Deleting project")
            self.stc.delete(self.hProject)
            assert_true(self.testVal)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            logger.info('****** Test Complete ******')
