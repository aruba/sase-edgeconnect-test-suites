import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.cli.flowscli import FlowsCli

pytestmark = [
    pytest.mark.datapath_sanity,
    pytest.mark.datapath_sanity_wan_harden,
    pytest.mark.test_presence_with_or_without_wan_harden
]
class PresenceWithOrWithoutWanHarden(FlowsCli,TestCase):
    """
    vxoa-3551:Wan harden - presence and with/without wan harden
    author: xkong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Login to tg1 & tg2H
        self.tgs = createAllTgInfos()
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_wan0_ip = self.tb_para['SP1_APPIP'].strip()
        self.sp_version = getApplianceVersion(self.spsessions[0], ret='first_3d_int')

    def test_PresenceWithOrWithoutWanHarden(self):
        #Verify traffic flows without any Issues
        self.__verifyFlowOK()

        self.step.genStep("Hardening wan interface")
        if self.sys_mode == self.drive_data['sys_mode'][1]:
            # 8.0 cmd: system router rtr3 ip <redacted-ip> harden
            # 8.1.2 cmd: system router rtr3 ip <redacted-ip> harden
            # 8.1.3 cmd: system router rtr3 ip <redacted-ip> security-mode 1
            if self.sp_version >= 813:
                self.spsessions[0].execute('system router rtr3 ip %s security-mode 1' % (self.spa_wan0_ip))
            else:
                self.spsessions[0].execute('system router rtr3 ip %s harden' % (self.spa_wan0_ip))
        else:
            if self.sp_version >= 813:
                self.spsessions[0].execute('interface wan0 security-mode 1')
            else:
                self.spsessions[0].execute('interface wan0 harden')
        self.spsessions[0].execute('wr mem')
        time.sleep(20)

        self.__verifyFlowNoOK()

        self.__unhardeningWanInterface()

        self.__verifyFlowOK()


    def __verifyTunnelUp(self):
        # Tunnels are created and up/active
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in self.spsessions:
            count = 0
            for i in range(10):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count >= 1:
                    break
                time.sleep(10)
            assert(count >= 1)


    def __verifyFlowNoOK(self):
        self.__verifyTunnelUp()
        self.__abortFlow()

        self.step.genStep("Send traffic from tga to tgb. Ping out from appliance, it should get response from peer.")
        pinging(self.tgs[0], self.tgs[1])
        time.sleep(30)
        assert_true(self.verifyFlowsCount(self.spsessions[0], expected=1, src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip'], loops=10, interval=10, ports=['0']))

        pingAbort(self.tgs[0])

        self.step.genStep("Send traffic from tgb to tga. Ping appliance wan interface from outside, it should be blocked.")
        pinging(self.tgs[1], self.tgs[0])
        time.sleep(30)
        assert_true(self.verifyFlowsCount(self.spsessions[0], expected=0, src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip'], loops=10, interval=10, ports=['0']))

        self.__abortFlow()

    def __abortFlow(self):
        self.step.genStep("Stop the traffic.")
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])

    def __verifyFlowOK(self):
        self.__verifyTunnelUp()
        self.__abortFlow()

        self.step.genStep("Send traffic from tga to tgb. Ping out from appliance, it should get response from peer.")
        pinging(self.tgs[0], self.tgs[1])
        time.sleep(30)
        assert_true(self.verifyFlowsCount(self.spsessions[0], expected=1, src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip'], loops=10, interval=10, ports=['0']))

        pingAbort(self.tgs[0])

        self.step.genStep("Send traffic from tgb to tga. Ping appliance wan interface from outside, it should work normally")
        pinging(self.tgs[1], self.tgs[0])
        time.sleep(30)
        assert_true(self.verifyFlowsCount(self.spsessions[0], expected=1, src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip'], loops=10, interval=10, ports=['0']))

        self.__abortFlow()

    def __unhardeningWanInterface(self):
        self.step.genStep("Unhardening wan interface")
        if self.sys_mode == self.drive_data['sys_mode'][1]:
            if self.sp_version >= 813:
                self.spsessions[0].execute('system router rtr3 ip %s security-mode 0' % (self.spa_wan0_ip))
            else:
                self.spsessions[0].execute('no system router rtr3 ip %s harden' % (self.spa_wan0_ip))
        else:
            if self.sp_version >= 813:
                self.spsessions[0].execute('interface wan0 security-mode 0')
            else:
                self.spsessions[0].execute('no interface wan0 harden')
        self.spsessions[0].execute('wr mem')
        time.sleep(20)


    def tearDown(self):
        try:
            self.__unhardeningWanInterface()
            self.__abortFlow()
            self.step.genStep("Clear all tg information.")
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
