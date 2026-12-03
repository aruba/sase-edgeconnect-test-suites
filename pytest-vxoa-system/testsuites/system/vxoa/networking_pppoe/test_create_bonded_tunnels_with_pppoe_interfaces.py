import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_mini,
    pytest.mark.TestCreateBondedTunnelsWithPPPoE
]
class TestCreateBondedTunnelsWithPPPoE(FlowsHelpers,TestCase):
    """
    VXOA-27736: Create bonded tunnels with PPPoE interfaces
        -Add appliances to Orchestrator 8.1.10
        -Configure pppoe interfaces on appliance
        -Configure Business intent overlays on orchestrator
        -Apply overlays on appliances
        -Check if the underlay and overlay tunnels are created using pppoe interfaces
        -Remove the pppoe interface from configuration-> pppoe.
        -Re-add the pppoe interface. Now it will have new IP address. 
        -The address in the deployment page will be changed as well.
        -Overlay should rebuild the bonded tunnels with the new IP addresses.
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['autop-vxa','autop-vxb']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['autop-rtrA']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxa_wan0 = self.tb_params['vxa-wan0-ip']
        self.vxa_lan0 = self.tb_params['vxa-lan0-ip']
        self.vxb_lan0 = self.tb_params['vxb-lan0-ip']
        self.vxb_wan0 = self.tb_params['vxb-wan0-ip']
        # PPPoE settings
        self.pppoe_id = 0
        self.pppoe_name = 'ppp0'
        self.pppoe_if = 'wan0'
        self.pppoe_rtr = 'rtr3'
        self.pppoe_user = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'chap'
        self.pppoe_config = [
            # [user, pwd, 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_user, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxa_wan0]
        ]
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1
        self.pppoe_ip = ''
        self.pppoe_state = ''
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.step.genStep('Push labels')
        self.gmsrest.pushLabels()

    def test_CreateBondedTunnelsWithPPPoE(self):
        self.step.genStep("Config PPPoE on %s" % self.vrs_name[0])
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)

        self.step.genStep("Config PPPoE on %s" % self.sp_name[0])
        self.__addRemovePPPoE('add')
        self.__configPPPoE()
        self.__recommendWaitTime()
        self.__verifyPPPoEStateAndIP()

        self.step.genStep('Config interface labels')
        self.__configInterfaceLabels()

        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data = {"name": ol, "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]},
                "useBackupOnBrownout": False,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": []}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Sleep 60 seconds")
        time.sleep(60)

        self.step.genStep('Check if the underlay and overlay tunnels are created using pppoe interfaces')
        self.__verifyCreatedTunnels(self.pppoe_ip)

        self.step.genStep('Remove the pppoe interface from configuration-> pppoe.')

        self.__getTunbugInfo(0)
        self.__addRemovePPPoE('remove')

        self.step.genStep('Re-add the pppoe interface. Now it will have new IP address. ')
        self.__addRemovePPPoE('add')
        self.__recommendWaitTime()
        self.__verifyPPPoEStateAndIP()
        self.__getTunbugInfo(1)

        self.step.genStep("Overlay should rebuild the bonded tunnels with the new IP addresses.")
        self.__verifyCreatedTunnels(self.pppoe_ip)

    def __getTunbugInfo(self, tb_index=0):
        if tb_index==0:
            self.step.genStep("tunbug before deleting the previous PPPoE devices from the prior test")
        else:
            self.step.genStep("tunbug after delete and re-add the PPPoE devices")
        ret_1 = self.spsessions[0].execute('tunbug nl')
        self.step.genInfo(ret_1)
        ret_2 = self.spsessions[0].execute('tunbug nn')
        self.step.genInfo(ret_2)

    def __configPPPoE(self):
        self.step.genStep("Remove wan0 from %s" % self.sp_name[0])
        vxa_wan0_rtr = self.__getILRMRouterName(self.spsessions[0], 'wan0')
        self.spsessions[0].execute('no system router %s' % vxa_wan0_rtr)

        self.step.genStep("Add a pppoe interface to the deployment page on %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router %s' % self.pppoe_rtr)
        self.spsessions[0].execute('system router %s create interface %s wan' % (self.pppoe_rtr, self.pppoe_name))
        self.spsessions[0].execute('system router %s pppoe %s inbound-max-bw 2000' % (self.pppoe_rtr, self.pppoe_id))
        self.spsessions[0].execute('system router %s pppoe %s outbound-max-bw 2000' % (self.pppoe_rtr, self.pppoe_id))
        self.spsessions[0].execute('system router %s pppoe %s security-mode 0' % (self.pppoe_rtr, self.pppoe_id))
        self.spsessions[0].execute('write memory')

    def __verifyPPPoEStateAndIP(self, loops=10, interval=15):
        self.step.genStep("Loop %d times to get PPPoE ip address" % loops)
        output = ''
        self.pppoe_state = 'DOWN'
        self.pppoe_ip = ''
        for num in range(0, loops):
            output = self.spsessions[0].execute('show interfaces %s' % self.pppoe_name, timeout=60)
            ppp_up = re.findall(r'Link up:\s*(\w+)', output, re.M)[0]
            self.step.genInfo("Loop: %d, state: %s" % (num + 1, ppp_up))
            if ppp_up == 'yes':
                self.pppoe_state = 'UP'
                self.pppoe_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', output, re.M)[0]
                break
            self.step.genInfo("Sleep %d seconds and try again" % interval)
            time.sleep(interval)
        self.step.genInfo(output)

        self.step.genStep("Verify PPPoE %s state: %s" % (self.pppoe_name, self.pppoe_state))
        assert_equal(self.pppoe_state, 'UP')

        self.step.genStep("Verify PPPoE %s ip address not empty: %s" % (self.pppoe_name, self.pppoe_ip))
        assert_true(self.pppoe_ip != '')

        self.step.genStep("Check if reboot required in teardown")
        if self.pppoe_state == 'UP' and self.pppoe_ip != '':
            self.reboot_required = 0

    def __configInterfaceLabels(self):
        self.step.genStep("Get lables, lan: [%s], wan: [%s]" % (self.lan_labels, self.wan_labels))
        lan_label_id = int(self.lan_labels['Voice'])
        wan_label_id = int(self.wan_labels['MPLS'])
        self.step.genStep("Get lan_label_id: [%s], wan_label_id: [%s]" % (lan_label_id, wan_label_id))

        self.step.genStep('Config interface labels on %s' % self.sp_name[0])
        self.step.genStep('Set lan0 label to be: Voice, ppp0 label to be: MPLS')
        vxa_lan0_rtr = self.__getILRMRouterName(self.spsessions[0], 'lan0')
        self.spsessions[0].execute('system router %s ip %s label %s' % (vxa_lan0_rtr, self.vxa_lan0, lan_label_id))
        self.spsessions[0].execute('system router %s pppoe %s label %s' % (self.pppoe_rtr, self.pppoe_id, wan_label_id))

        self.step.genStep('Config interface labels on %s' % self.sp_name[1])
        self.step.genStep('Set lan0 label to be: Voice, wan0 label to be: MPLS')
        vxb_lan0_rtr = self.__getILRMRouterName(self.spsessions[1], 'lan0')
        self.spsessions[1].execute('system router %s ip %s label %s' % (vxb_lan0_rtr, self.vxb_lan0, lan_label_id))
        vxb_wan0_rtr = self.__getILRMRouterName(self.spsessions[1], 'wan0')
        self.spsessions[1].execute('system router %s ip %s label %s' % (vxb_wan0_rtr, self.vxb_wan0, wan_label_id))

    def __getILRMRouterName(self, sp_session, interfaceName='lan0'):
        self.step.genStep('Get Router Name rtr1/rtr2/rtr3/... by interface name lan0/wan0/lan1/wan1/...')
        rtr_ret = ''
        response = sp_session.execute('show running-config')
        rtr_config = response.split('\r\n')
        for row in rtr_config:
            if 'system router rtr' in row.strip() and 'create interface %s' % interfaceName in row.strip():
                self.step.genInfo("Matched for %s: %s" % (interfaceName, row.strip()))
                rtr_ret = re.findall(r"system router\s(\w+)", row.strip())[0]
                break
        return rtr_ret

    def __verifyCreatedTunnels(self, src_ip):
        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)
        result = self.spsessions[0].execute("sh tunnel summary")
        assert_true('bondedTunnel_' in result and 'tunnel_' in result)

        ret2 = self.spsessions[0].execute("show tunnel to_%s_MPLS-MPLS brief" % self.sp_name[1])
        tn_local_ip = re.findall(r'Local IP address:\s*?([0-9.]+)', ret2, re.M)[0]
        assert_equal(tn_local_ip, src_ip)

    def __addRemovePPPoE(self, opt='add'):
        self.step.genStep("Config PPPoE on %s on %s" % (self.pppoe_if, self.sp_name[0]))
        cmd_x = 'interface %s virtual pppoe' % self.pppoe_name
        cmd_y = 'username %s password %s' % (self.pppoe_user, self.pppoe_pwd)
        cmd_z = 'etherdev %s' % self.pppoe_if
        if opt=='remove':
            self.spsessions[0].execute('no %s' % cmd_x, timeout=90)
        if opt=='add':
            self.spsessions[0].execute('%s %s %s' % (cmd_x, cmd_y, cmd_z), timeout=90)
        self.spsessions[0].execute('wr m', timeout=90)
        self.__recommendWaitTime()

    def __recommendWaitTime(self, wait=90):
        # recommend you to wait for some time while adding and removing the interfaces.
        # Race condition might be occurring while adding and removing pppoe interfaces.
        self.step.genStep("Recommend to wait for some time while adding and removing PPPoE interfaces")
        self.step.genStep("Sleep %s seconds" % wait)
        time.sleep(wait)

    def __rebootAppliance(self, sp):
        self.step.genStep("Reboot appliance")
        self.spsessions[sp].execute('wr m')
        self.spsessions[sp].execute('reboot')
        time.sleep(5)
        self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([self.spsessions[sp]])
        self.step.genStep("Wait 45 seconds to reboot %s" % self.sp_name[sp])
        time.sleep(45)
        self.step.genStep("Regain appliance %s session" % self.sp_name[sp])
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 4))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Remove applied overlay.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            self.step.genStep("Remove PPPoE interface %s" % self.pppoe_name)
            self.spsessions[0].execute('no system router %s' % self.pppoe_rtr)
            self.spsessions[0].execute('no interface %s virtual pppoe' % self.pppoe_name, timeout=90)
            self.spsessions[0].execute('wr m', timeout=90)
            time.sleep(10)

            self.step.genStep("Restore interfaces")
            self.__restoreInterfaces(0)

            if self.reboot_required == 1:
                self.__rebootAppliance(0)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)