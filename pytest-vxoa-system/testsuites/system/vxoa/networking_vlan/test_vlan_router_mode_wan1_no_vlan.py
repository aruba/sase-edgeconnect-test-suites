import pytest
from api.common.apmgm_dependency import *
import string

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_router,
    pytest.mark.networking_vlan,
    pytest.mark.TestVlanRouterModeWan1NoVlan,
    pytest.mark.skip()
]
class TestVlanRouterModeWan1NoVlan(TestCase):
    """
    vxoa-3731:VLAN_Router_Mode_wan1_no_vlan
    SP <-> wan1 (no vlan) -> traffic should not have tag
    Tested on testbed pvx100auto: auto-tga5 (eth1) + auto-vxa (wan1) + auto-wanem2 (eth3)
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # vxa
        self.sps = ApMgmGlobals.getApplianceByIndex('auto-vxa')
        self.sps['mgmt_addr'] = str(self.drive_data['mgmt_ip'][1])
        self.step.genInfo("vxa sps: %s" % self.sps)
        self.spsession = ApplianceSession(self.sps)
        # tga5
        self.tgs = createSpecificTgInfos(['auto-tga5'])
        # wanem2
        self.wanemsession = createWanemCliSession(1)
        # testbed params
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # tga5 eth1: <redacted-ip>
        self.tg_dp_ip = self.tb_para['TG12_DPIP']
        # spa wan1: <redacted-ip>
        self.sp_wan = self.tb_para['SP11_APPIP']
        # wanem2 eth3: <redacted-ip>
        self.wanem_dp_ip = self.tb_para['WANEM_DPIP2']

        # tcpdump tmp log, do NOT use word vlan in tmp file name otherwise the verify section will FAIL
        self.tg_vlan_log = '/tmp/tg_tcpdump_tmp_log.txt'
        self.wanem_vlan_log = '/tmp/wanem_tcpdump_tmp_log.txt'
        # how many tcpdump count you want to capture
        self.dump_cnt = 30

    def test_VlanRouterModeWan1NoVlan(self):
        # Erase system network memory
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        self.spsession.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        # remove wan1 vlan
        wan_name = 'wan1'
        wan_rtr = self.__getRTRNumber(self.spsession, wan_name)
        wan_ip = self.sp_wan
        wan_nh = self.wanem_dp_ip
        cmds = [
            'no system router %s' % wan_rtr,
            'system router %s create interface %s both' % (wan_rtr, wan_name),
            'system router %s ip %s /24 nexthop %s vlan 0' % (wan_rtr, wan_ip, wan_nh),
            'system router %s ip %s outbound-max-bw 1000' % (wan_rtr, wan_ip),
            'system router %s ip %s security-mode 0' % (wan_rtr, wan_ip),
            'write memory'
        ]
        list(map(lambda x: self.spsession.execute(x), cmds))
        time.sleep(10)

        # Send tagged traffic: ping wanem2 eth3 from tga5 eth1
        self.step.genStep("Send tagged traffic: ping wanem2 eth3 from tga5 eth1")
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.wanem_dp_ip)

        # Capture tagged traffic spa wan side
        self.step.genStep("Capture tagged traffic on wanem2 eth3")
        #self.wanemsession.execute("rm -f %s" % string.replace(self.wanem_vlan_log, '.txt', '*.txt'))
        self.wanemsession.execute("rm -f %s" % self.wanem_vlan_log.replace('.txt', '*.txt'))
        self.wanemsession.execute("tcpdump -i eth3 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.wanem_vlan_log))
        # Sleep 30 seconds
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        # Verify wan side tag
        self.step.genStep("Verify tagged traffic on wanem2")
        wanem_log = self.wanemsession.execute("tcpdump -i eth3 -n -e -r %s" % self.wanem_vlan_log)
        time.sleep(5)
        self.step.genStep("Wan side traffic should not have vlan tag")
        assert_false("vlan" in wanem_log)

        self.step.genStep("Abort tagged traffic")
        pingAbort(self.tgs[0])

    def __getRTRNumber(self, spsession, interfaceName='wan1'):
        # get the rtr1/rtr2/rtr3/... by interface name wan0/wan1/wan2/...
        rtr_ret = 'rtr2'
        response = spsession.execute('show running-config')
        rtr_config = response.split('\r\n')
        for row in rtr_config:
            if 'system router rtr' in row.strip() and 'create interface %s' % interfaceName in row.strip():
                self.step.genInfo("Matched rtr number for %s: %s" % (interfaceName, row.strip()))
                rtr_ret = re.findall(r"system router\s(\w+)", row.strip())[0]
                break
        self.step.genInfo("interfaceName: %s, RTR: %s" % (interfaceName, rtr_ret))
        return rtr_ret

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            pingAbort(self.tgs[0])

            self.step.genStep('Close tgs')
            clearAllTgInfos(self.tgs)

            self.step.genStep('Close wanem2')
            closeWanemCliSession(self.wanemsession)

            self.step.genStep("Close vxa")
            self.spsession.execute('write memory')
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)