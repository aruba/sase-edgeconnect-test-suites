import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1463,
    pytest.mark.test_13_vrrp_verify_vrrp_with_ipsla_configured
]
class test13VrrpVerifyVrrpWithIpslaConfigured(SystemVxoaVRRPTempESW1463, TestCase):
    """
    Steps:--
        1. Update Deployment Profile for ECVA & ECVB with VLAN id
        2. Create a VLAN Interface on TGA with Link Local Ip & add Static route on TG
        3. Configure VRRP on ECVA & ECVB
        4. Configure IPSLA As Vrrp Monitor
        5. Bring the lan0 interface of ECVA Down and Verify IPSLA Config change for VRRP
        6. Bring the lan0 interface of ECVA Up and Verify IPSLA Config change for VRRP

    Jira Id :-- VXOA-79798
    author: vikas
    Category/group:VRRP
    Feature:VRRP
    CFD: TE-1357
    Supported version: <redacted-ip>


    """
    def setUp(self):
        self.init()
        self.temp_vlan_ip = self.drive_data['temp_vlan_ip_range'][0]
        self.temp_vlan_id = self.drive_data['temp_vlan_id'][0]
        self.vrrp_ipsla_tmp_values = [50,130]
        self.ipsla_mgr_name = self.drive_data['vrrp_ipsla_mgr'][0]

    def test_13_vrrp_verify_vrrp_with_ipsla_configured(self):
        self.step.genStep("Update VLAN id on Lan0 interface of ECVA & ECVB")
        self.update_vlan_id(sp=self.sps[0], interface='lan0', vlan_id=self.temp_vlan_id)
        self.update_vlan_id(sp=self.sps[1], interface='lan0', vlan_id=self.temp_vlan_id)

        self.step.genStep("Create a VLAN Interface on TGA with Link-local IP")
        self.step.genInfo(self.tgs['tgsess'].execute(f"vconfig add eth1 {self.temp_vlan_id}"))
        ip = self.temp_vlan_ip + str(int(self.temp_vlan_id) + 3)
        self.step.genInfo(self.tgs['tgsess'].execute(
            f"ifconfig eth1.{self.temp_vlan_id} {ip} netmask 255.255.255.224  broadcast {self.temp_vlan_ip}255 up"))

        self.step.genStep("Add static route on TGA")
        vip = self.temp_vlan_ip + str(int(self.temp_vlan_id) + 4)
        self.tgs['tgsess'].execute(f'route add default gw {vip}')
        self.step.genInfo(f'route add default gw {vip}')

        self.step.genStep("Configure VRRP when LAN Interfaces are configured with link local IP")
        self.configVRRPByRest(sp=0,vipaddr=vip +'/27' ,priority=int(self.master_prirority),
                              interface = f'lan0.{self.temp_vlan_id}')
        self.configVRRPByRest(sp=1, vipaddr=vip +'/27' ,priority=int(self.backup_prirority) ,
                              interface = f'lan0.{self.temp_vlan_id}')
        self.step.genInfo("Waiting for assigning master & backup")
        time.sleep(100)
        self.step.genStep("Configure IPSLA with VRRP Monitor Config & Verify")
        json_data = {
            self.ipsla_mgr_name:{
                          "mgrName": self.ipsla_mgr_name,
                          "operation": {
                            "OPR_vrrp-monitor_80": {
                              "type": "vrrp-monitor",
                              "port-name": f"lan0.{self.temp_vlan_id}"
                            }
                          },
                          "upAction": {
                            "UP_ACTION_vrrp-prio_82": {
                              "type": "vrrp-prio",
                              "port-name": f"lan0.{self.temp_vlan_id}",
                              "inc": str(self.vrrp_ipsla_tmp_values[1])
                            }
                          },
                          "downAction": {
                            "DN_ACTION_vrrp-prio_81": {
                              "type": "vrrp-prio",
                              "port-name": f"lan0.{self.temp_vlan_id}",
                              "dec": str(self.vrrp_ipsla_tmp_values[0])
                            }
                          },
                          "enable": True,
                          "comment": "Vrrp test",
                          "interval": "5",
                          "gms_marked": False
                        }
        }
        available_data = applianceGetBySp(RestURL.IPSLA_CONFIG_MANAGERS, self.sps[0])
        available_data.update(json_data)
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, available_data, self.sps[0])
        self.step.genInfo(ret)
        self.step.genStep("Verify the IPSLA Status")
        self.checkIPSLAStateUp(sp=0)
        self.step.genStep(f"Bring down the lan0.{self.temp_vlan_id} interface of ECVA & Verify Vrrp Priority is changed or not")
        self.spsessions[0].execute(f'interface lan0.{self.temp_vlan_id} shut')
        time.sleep(10)
        self.checkIPSLAStateDown(sp=0)
        self.ecva_vrrp_priority = self.getVRRPByRest(sp=0)[0]['priorityState']
        assert_true(self.ecva_vrrp_priority == int(self.master_prirority) - self.vrrp_ipsla_tmp_values[0],
                    'ECVA priority value is not decreased as per IPSLA Rule')

        self.step.genStep(f"Bring up the lan0.{self.temp_vlan_id} interface of ECVA & Verify Vrrp Priority is changed or not")
        self.spsessions[0].execute(f'no interface lan0.{self.temp_vlan_id} shut')
        time.sleep(20)
        self.checkIPSLAStateUp(sp=0)
        self.ecva_vrrp_priority = self.getVRRPByRest(sp=0)[0]['priorityState']
        assert_true(self.ecva_vrrp_priority == int(self.master_prirority) + self.vrrp_ipsla_tmp_values[1] -
                    self.vrrp_ipsla_tmp_values[0],
                    'ECVA priority value is not increased as per IPSLA Rule')

    def tearDown(self):
        try:
            self.step.genStep("Remove VRRP Config and Deployment Profile Changes on ECVA & ECVB")
            self.deleteVRRP(sp=0)
            self.deleteVRRP(sp=1)
            self.update_vlan_id(sp=self.sps[0], interface='lan0', vlan_id='0')
            self.update_vlan_id(sp=self.sps[1], interface='lan0', vlan_id='0')
            self.step.genInfo(self.tgs['tgsess'].execute(f"vconfig rem eth1.{self.temp_vlan_id}"))
            self.step.genStep("Remove IPSLA Manager")
            available_data = applianceGetBySp(RestURL.IPSLA_CONFIG_MANAGERS, self.sps[0])
            available_data.pop(self.ipsla_mgr_name)
            appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, available_data, self.sps[0])
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def checkIPSLAStateUp(self, loop=15,sp=None):
        for i in range(loop):
            self.step.genInfo(f'Loop [{i}]----Verify Oper Status to be Up')
            response = self.spsessions[sp].execute("show ip-tracking manager")
            lines = response.splitlines()
            status = {}
            for line in lines:
                if ":" in line:
                    fields_array = line.split(':')
                    status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()
            status_list = status
            self.step.genInfo("Oper Status: %s" % str(status_list))
            if status_list['Oper Status'] == 'Up':
                    self.step.genStep("IPSLA is Up")
                    break
            else:
                    time.sleep(5)

    def checkIPSLAStateDown(self, loop=15,sp=None):
        for i in range(loop):
            self.step.genInfo(f'Loop [{i}]----Verify Oper Status to be Down')
            response = self.spsessions[sp].execute("show ip-tracking manager")
            lines = response.splitlines()
            status = {}
            for line in lines:
                if ":" in line:
                    fields_array = line.split(':')
                    status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()
            status_list = status
            self.step.genInfo("Oper Status: %s" % str(status_list))
            if status_list['Oper Status'] == 'Down':
                self.step.genStep("IPSLA is Down")
                break
            else:
                time.sleep(5)