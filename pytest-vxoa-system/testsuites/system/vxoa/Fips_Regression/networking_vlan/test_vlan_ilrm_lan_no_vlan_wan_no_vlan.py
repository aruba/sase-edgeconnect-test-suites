import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.FIPS_Regression,
    pytest.mark.fips_l2,
    pytest.mark.l2_fips4
]
class TestVlanILRMLanNoVlanWanNoVlan(TestCase):
    """
    vxoa-3687:VLAN_ILRM_lan_no_vlan_wan_no_vlan
    lan (no vlan) <-> SP <-> wan (no vlan) -> traffic should not have tag
    author: mchavda
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.sps = ApMgmGlobals.getApplianceByIndex('auto-vxd')
        # self.spsession = ApplianceSession(self.sps)
        # self.tgs = createSpecificTgInfos(['auto-tgd'])
        self.sps = ApMgmGlobals.getApplianceByIndex('fips3a-ecxs')
        self.spsession = ApplianceSession(self.sps)
        self.tgs = createSpecificTgInfos(['fips3-tga'])
        self.wanemsession = createWanemCliSession(0)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # self.tg_dp_ip = self.tb_para['TG4_DPIP']
        # self.sp_wan = self.tb_para['SP4_APPIP']
        # self.wanem_dp_ip = self.tb_para['WANEM_DPIP6']
        self.tg_dp_ip = self.tb_para['tga-eth1']
        self.sp_wan = self.tb_para['SP1_APPIP']
        self.wanem_dp_ip = self.tb_para['WANEM_DPIP1']
        # tcpdump tmp log, do NOT use word vlan in tmp file name otherwise the verify section will FAIL
        self.tg_vlan_log = '/tmp/tg_tcpdump_tmp_log.txt'
        self.wanem_vlan_log = '/tmp/wanem_tcpdump_tmp_log.txt'
        # how many tcpdump count you want to capture
        self.dump_cnt = 10
        self.skip_errors = True

    def test_VlanILRMLanNoVlanWanNoVlan(self):
        # Erase system network memory
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        self.spsession.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        # Send tagged traffic from tgd eth1 to wanem1 eth1
        self.step.genStep("Send tagged traffic: ping wanem1 eth1 from tgd eth1")
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.wanem_dp_ip)

        # Capture tagged traffic on spd lan side
        self.step.genStep("Capture tagged traffic on tga eth1")
        self.tgs[0]['tgsess'].execute("rm -f %s" % self.tg_vlan_log)
        self.tgs[0]['tgsess'].execute("tcpdump -i eth1 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.tg_vlan_log))
        # Capture tagged traffic spd wan side
        self.step.genStep("Capture tagged traffic on wanem1 eth1")
        self.wanemsession.execute("rm -f %s" % self.wanem_vlan_log)
        self.wanemsession.execute("tcpdump -i eth1 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.wanem_vlan_log))
        # Sleep 30 seconds
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        # Verify lan side tag
        self.step.genStep("Verify tagged traffic on tgd")
        tg_log = self.tgs[0]['tgsess'].execute("tcpdump -i eth1 -n -e -r %s" % self.tg_vlan_log)
        time.sleep(5)
        self.step.genStep("Lan side traffic should not have vlan tag")
        assert_false("vlan" in tg_log)
        # Verify wan side tag
        self.step.genStep("Verify tagged traffic on wanem1")
        wanem_log = self.wanemsession.execute("tcpdump -i eth1 -n -e -r %s" % self.wanem_vlan_log)
        time.sleep(5)
        self.step.genStep("Wan side traffic should not have vlan tag")
        assert_false("vlan" in wanem_log)

        self.step.genStep("Abort tagged traffic")
        pingAbort(self.tgs[0])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            pingAbort(self.tgs[0])

            self.step.genStep('Close tg')
            clearAllTgInfos(self.tgs)

            self.step.genStep('Close wanem')
            closeWanemCliSession(self.wanemsession)

            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)