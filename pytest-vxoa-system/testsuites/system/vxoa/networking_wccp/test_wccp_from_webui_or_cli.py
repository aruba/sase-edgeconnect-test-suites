import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import random
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_wccp,
    pytest.mark.networking_wccp,
    pytest.mark.TestWCCPFromWebUIOrCLI
]
class TestWCCPFromWebUIOrCLI(TestCase):
    """
    vxoa-2992:WCCP from WebUI/CLI.
    The purpose of this test case is to test WCCP from WebUI/CLI.
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # We will use testbed offshore4-vxb and offshore4-nx1700c to config WCCP
        self.sp_name = ['spa', 'spb', 'spc']
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
            ApMgmGlobals.getApplianceByIndex('c')
        ]
        for i, sp in enumerate(self.sps):
            self.step.genInfo('%s: %s' % (self.sp_name[i], sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # We will send traffic from tga to tgb.
        self.tg_name = ['tga2', 'tga', 'tgb']
        self.tgs = createAllTgInfos()
        for i, tg in enumerate(self.tgs):
            self.step.genInfo('%s:%s' % (self.tg_name[i], tg))
        self.flowscli = FlowsCli()
        self.port = ["5001"]
        self.other_app = 'no'

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.vr1_g2 = self.tb_para['VR1_G2']

        # Add WCCP service group and fill all information:
        # most important ones are: service group, interface, protocol, router IP address, assignment forwarding
        # Note: IPv4 use service group 51 and 52. If IPv6, use service group 53 and 54.
        self.service_group = [
            [51, self.vr1_g2, 'tcp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
            [52, self.vr1_g2, 'udp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable']
        ]
        self.exp_status = ["ACTIVE, DESIGNATED","ACTIVE","BACKUP, DESIGNATED","BACKUP","INIT, DESIGNATED","INIT"]

    def __verifyOperStatusActiveDesignated(self, spsession, expected):
        for sg in self.service_group:
            response = spsession.execute("show wccp %s" % sg[0])
            oper_state = re.findall(r'Oper State:\s+(.*)', response, re.M)[0].strip()
            self.step.genInfo("Service Group: %s, Oper State: %s, Expected: %s" % (sg[0], oper_state, expected))
            assert_equal(oper_state, expected)

    def __sendFlow(self):
        self.step.genStep("Send tcp traffic from tga to tgb on port: %s" % self.port)
        self.step.genInfo("tga: %s" % self.tgs[1])
        self.step.genInfo("tgb: %s" % self.tgs[2])
        sendTrafficsOnPortsByIperf(self.tgs[2], self.tgs[1], self.port, protocol='tcp')

    def __verifyFlow(self, spsession, num):
        assert_true(self.flowscli.verifyFlowsCount(spsession, expected=num, loops=10, interval=10, ports=self.port))
        self.step.genInfo('Matched flows: %s' % self.flowscli.flows)

    def __verifyNoErrorInLogFile(self, spsession):
        """
        offshore4-VXB (config) # sh log match wccp
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1107560768: [wccpd.INFO]: WCCP GRP 51: wan0: sent HERE-I-AM to <redacted-ip> 128/128 (bytes)
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP wan0  : Rx 196 bytes from <redacted-ip>
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 52: wan0: rxed ICU from rtr <redacted-ip> (rtr id: <redacted-ip>, recv id 0x5363).
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 52: unload rtr view: # routers 1
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 52: unload rtr view: # appliances 1
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 52: unload rtr view: wc id mask assign: redirect to appliance: <redacted-ip>: YES
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 52: ICU wc-id-element:wc-id: <redacted-ip> weight: 100 rx_mask_flag: 2
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 52: RX assign map: rtr id: <redacted-ip> MASK: src:dip:sport:dport: 0x00000001:0x080
        :0x0000:0x0000 values: 2 value[0] => <redacted-ip>
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 52: RX redirect status: rtr id: <redacted-ip> to self: 2/2 buckets (mask assign)
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP wan0  : Rx 196 bytes from <redacted-ip>
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 51: wan0: rxed ICU from rtr <redacted-ip> (rtr id: <redacted-ip>, recv id 0x53a2).
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 51: unload rtr view: # routers 1
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 51: unload rtr view: # appliances 1
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 51: unload rtr view: wc id mask assign: redirect to appliance: <redacted-ip>: YES
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 51: ICU wc-id-element:wc-id: <redacted-ip> weight: 100 rx_mask_flag: 2
        Sep  2 04:22:54 2016 offshore4-VXB wccpd[5465]: TID 1115953472: [wccpd.INFO]: WCCP GRP 51: RX assign map: rtr id: <redacted-ip> MASK: src:dip:sport:dport: 0x00000001:0x080
        :0x0000:0x0000 values: 2 value[0] => <redacted-ip>
        """
        # Check if we have any [wccpd.WARNING]/[wccpd.ERROR] in recent logs(too many logs we only need latest 50 rows).
        response = spsession.execute("sh log match wccp")
        self.step.genInfo("Checking if we have any wccpd.warning or wccpd.error in the recent logs(latest 50 rows).")
        response = response.split('\r\n')[-50:]
        no_wccpd_war_err = 0
        for ret in response:
            if len(re.findall("warning|error", ret, re.I)) > 0:
                self.step.genInfo("Matched Warning/Error: %s" % ret)
                no_wccpd_war_err = 1
                break
        assert_equal(no_wccpd_war_err, 0)

    def __verifyAlarm(self, spsession, alarm_cnt):
        """
        offshore4-VXB (config) # show alarms outstanding
        #   Seq  Date                Type  Sev A Source             Description
        --- ---- ------------------- ----- --- - ------------------ -----------------
          1    1 2016/08/30 18:38:48    SW WAR N system             Admin password is not yet changed
        offshore4-VXB (config) # show alarms summary
        Alarm Summary counts:
         Outstanding Alarms: 1

         Critical Alarms:    0
         Major Alarms:       0
         Minor Alarms:       0
         Warning Alarms:     1

         Tunnel Alarms:      0  Traffic Class Alarms: 0
         Equipment Alarms:   0  Software Alarms: 1
        """
        response = spsession.execute("show alarms summary")
        alarm_act = re.findall(r'Outstanding Alarms:\s*(\d+)', response, re.M)[0]
        self.step.genInfo("Outstanding Alarms: %s, Expected: %s" % (alarm_act, alarm_cnt))
        assert_true(int(alarm_act) <=1 or int(alarm_act)<=int(alarm_cnt))

    def test_WCCPFromWebUIOrCLI(self):
        self.step.genStep("Login to testbed offshore4 and config wccp on offshore4-vxb and/or offshore4-nx1700b.")
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Enable 'Automatically establish tunnels' and 'Use shared subnet information'")
            sess.execute("system auto-tunnel enable")
            sess.execute("system auto-subnet add-local enable")

            self.step.genStep("Use the system network-memory command to erase system network memory.")
            sess.execute("system network-memory erase")
            time.sleep(5)

            if num >= 1:
                self.step.genStep("Ensure there is no alarms and system is in normal")
                self.__verifyAlarm(sess,0)

                self.step.genStep("Enable WCCP")
                sess.execute("wccp enable")

                self.step.genStep("Add WCCP service group and fill all information.")
                for sg in self.service_group:
                    sess.execute("no wccp %s" % sg[0])
                    sess.execute("wccp %s router %s protocol %s interface %s priority %s forwarding-method %s weight %s" % (sg[0],sg[1],sg[2],sg[3],sg[4],sg[5],sg[6]))
                    sess.execute("wccp %s assignment-method %s assignment-detail %s" % (sg[0],sg[7],sg[8]))
                    sess.execute("wccp %s compatibility-mode %s" % (sg[0],sg[9]))
                    sess.execute("wccp %s force-l2-return %s" % (sg[0],sg[10]))
                    sess.execute("wccp %s admin up" % sg[0])
                time.sleep(10)
                sess.execute("show wccp detail")

        self.step.genStep("Assuming you have already configured wccp and same service group(s) on attached router")
        # Telnet to 3750B router found it's already done.
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Ensure appliance becomes: Active, Designated")
        self.__verifyOperStatusActiveDesignated(self.spsessions[1], self.exp_status[0])

        self.step.genStep("If more than one appliances ensure others are as Active only.")
        self.__verifyOperStatusActiveDesignated(self.spsessions[2], self.exp_status[1])

        self.step.genStep("Launch traffic and ensure traffic falls into right WCCP and can reach remote end")
        self.__sendFlow()
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)
        self.__verifyFlow(self.spsessions[1], 1)
        self.__verifyFlow(self.spsessions[2], 0)

        self.step.genStep("Ensure no alarm is reported except the one if service group(s) is/are down")
        # We will always have one alarm 'Admin password is not yet changed' by default. so alarm_cnt=1
        self.__verifyAlarm(self.spsessions[1], 1)
        self.__verifyAlarm(self.spsessions[2], 1)
        # Try to admin down one of the service group on spb see if have any alarm reported.
        self.spsessions[1].execute("wccp %s admin down" % self.service_group[random.randint(0,1)][0])
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        self.__verifyAlarm(self.spsessions[1], 1)

        self.step.genStep("Check log file and ensure no error is reported as a result of above test cases")
        """
        Three ways to view message log:
        1. WebUI -> Support -> Log Viewer -> Enter 10000 in the Record Count -> Enter wccp in the Search.
        2. WebUI -> Support -> Debug Files -> Files -> Logs -> Click on messages -> Download Selection to My Computer.
           Once the file is downloaded, open it using wordpad or notepad and search for wccp on the recent logs.
        3. From the CLI enter the commands below:
            offshore4-VXB > en
            offshore4-VXB # sh log match wccp
        """
        self.__verifyNoErrorInLogFile(self.spsessions[1])
        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByIperf(self.tgs[2], self.tgs[1])
            clearAllTgInfos(self.tgs)
            #resetTunnel(self.spsessions, self.sps)
            for num, sess in enumerate(self.spsessions):
                if num >= 1:
                    for sg in self.service_group:
                        sess.execute("no wccp %s" % sg[0])
                    sess.execute("wccp disable")
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)