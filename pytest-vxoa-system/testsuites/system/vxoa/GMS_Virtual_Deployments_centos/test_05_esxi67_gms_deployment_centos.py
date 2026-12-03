import pytest
import lab_credentials
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_gms_virtual_deployments_temp import SystemGmsVirtualDeploymentsTemp
import session


pytestmark = [
    pytest.mark.system_gms_virtual_deployment_test_centos,
    pytest.mark.test_05_esxi67_gms_deployment_centos
]
class Test05ESXi67GMSDeplyoment(SystemGmsVirtualDeploymentsTemp, TestCase):
    """
    : GMS Virtual Deployment on ESXi67.
    Description:Create VXOA on ESXi67 using ovftool.exe commands and verify and delete VM on Hypervisor.
    Supported Version: All
    author: jkumar

    Steps:
    1. Create VM on hypervisor with name GMS by downloading image from build server.
    2. Config portal and account deatils.
    3. Approve it on portal.
    4. send ping traffic from the TG to GMS and verfiy response.
    5. Verify the portal registered and gms service status to confirm proper working of image
    6. Remove GMS VM and Image on hypervisor.

    """

    def setUp(self):
        self.init()
        self.windows_hypervisor = self.drive_data['windows_itest'][0]
        self.wins = ApMgmGlobals.getTestbed().components(role='wincli')
        self.vm_id = None
        for entry in self.wins:
            if entry['mgmt_addr'] == self.windows_hypervisor:
                entry['windows7'] = True
                self.windows_sess = WinSession(entry)
        self.vshpere_hypervisor = self.drive_data['esxi67'][0]
        self.vmware_host = ApMgmGlobals.getTestbed().components(role='hypervisor')
        for entry in self.vmware_host:
            if entry['mgmt_addr'] == self.vshpere_hypervisor:
                self.vshpere_hypervisor_sess = session.VMware_ESXi_Shell(entry)
        self.tg_name = ['tg1-fc14']
        self.tg_info = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.jump_host_session = self.tg_info[0]['tgsess']
        self.gms_details['mgmt_addr'] = self.tb_params["ESXI_6_7_IP_ADDR"]
        self.mac_address = self.tb_params["ESXI_6_7_MAC_ADDR"]

    def test_05_esxi67_gms_deployment(self):
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'], connection_expected=False)
        time.sleep(30)
        self.step.genStep("test to create and verify gms on hypervisor %s" % self.vshpere_hypervisor)
        self.create_vm_on_esxi_hypervisor_from_windows_host(self.windows_sess)
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'])
        time.sleep(30)
        self.gms_admin_and_root_password_change(self.jump_host_session)

        self.gms_portal_config_and_approve()

        self.step.genStep("start verification suggested by Vaijayanthi")
        self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                        password=self.gms_details['password'])

        data1 = self.verify_gms_users(self.vm_sess)
        assert_true(self.def_usr_gms in data1 and self.def_usr_admin in data1)

        data111 = self.verify_os(self.vm_sess)
        assert_true(self.operating_system in data111)

        data2 = self.verify_syslog_proxy_open_ports(self.vm_sess, self.syslog_proxy_ports)
        assert_true(len(data2) == 0, "Extra ports opened than expected {}".format(data2))

        data222 = self.verify_tcp_open_ports(self.vm_sess, self.tcp_ip_ports)
        assert_true(len(data222) == 0, "Extra ports opened than expected {}".format(data222))

        data3, data4 = self.verify_firewall(self.vm_sess)
        assert_true(self.firewall_state == data3)
        assert_true(self.firewall_services == data4)

        data5 = self.login_as_default_usr_pass(vm_ip=self.gms_details['mgmt_addr'], username='admin', password=lab_credentials.get('lab_password'))
        self.step.genInfo(self.default_usr_war in data5)

        data6 = self.verify_swap_memory(self.vm_sess)
        assert_true(int(data6['swap']['total'][:-1]) >= self.swap_mem, "Check for swap >= 64 GB")

        # data7 = self.verify_uuid_from_mysql(self.vm_sess)
        # assert_true(data7)

        data8 = self.verify_platforms(self.vm_sess)
        assert_true(data8 == self.vmware)

        data9, data10, data101 = self.verify_db_server_stop_start(self.vm_sess)
        assert_true([True for i in data101 if self.mysql_running_msg in i])
        assert_true([True for i in data9 if self.db_stopped_msg in i])
        assert_true([True for i in data10 if self.mysql_starting_msg in i])
        assert_true([True for i in data10 if self.mysql_started_msg in i])
        assert_true([True for i in data10 if self.db_started_msg in i])

        data11 = self.verify_dot_not_in_path_var(self.vm_sess)
        assert_true("." not in data11)

        data12 = self.verify_nslookup_output(self.vm_sess)
        assert_true(self.nslookup in data12)
        data13 = self.verify_dig_output(self.vm_sess)
        assert_true(self.dig in data13)
        data14 = self.verify_whois_output(self.vm_sess)
        assert_true(self.whois in data14)

        data15 = self.verify_ulimit_output(self.vm_sess)
        assert_true(self.ulimit in data15)

        data16 = self.verify_openssl_version(self.vm_sess)
        assert_true(self.openssl_ver in data16)

        data17 = self.verify_fips_mode(self.vm_sess)
        assert_true(self.fips_mode in data17)

        # data18, data181, data182, data183 = self.verify_orch_setup_options(self.vm_sess, vm_platform='esxi')
        # assert_true(self.operating_system_rocky_linux in data18)
        # assert_true(self.operating_system_rocky_linux in data181)
        # assert_true(self.operating_system_rocky_linux in data182)
        # assert_true(self.operating_system_rocky_linux in data183)

    def create_vm_on_esxi_hypervisor_from_windows_host(self, hypervisor_sess):
        """
            create vxoa vm from esxi using CLI commands
        """
        self.step.genStep(
            "Create GMS on ESXi67:%s using Windows:%s" % (self.vshpere_hypervisor, self.windows_hypervisor))
        hypervisor_sess.execute("cd c:\download\orchestrator")
        hypervisor_sess.execute("md %s" % self.gms_build,timeout=10)
        hypervisor_sess.execute("cd %s" % self.gms_build,timeout=10)
        self.step.genInfo(("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/%s/Orchestrator-%s-sha256.ova") % (
                self.gms_build, self.gms_build.rsplit(".", 1)[0]))
        response = hypervisor_sess.execute(
            ("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/%s/Orchestrator-%s-sha256.ova") % (
                self.gms_build, self.gms_build.rsplit(".", 1)[0]),timeout=600)
        #logger.info(response)
        self.clear_buffer(hypervisor_sess)
        logger.info(hypervisor_sess.execute("dir"))
        # assert_true("100%" in response)
        # time.sleep(3)
        hypervisor_sess.execute("cd c:/ovftool*")
        hypervisor_sess.execute(
            'ovftool.exe --acceptAllEulas --machineOutput --noSSLVerify --name=%s --diskMode=thick --net:"VM Network"="VM Network" --datastore=datastore1 file:/c:/download/orchestrator/%s/Orchestrator-%s-sha256.ova vi://root:<set-password>@%s' % (
                self.vm_name, self.gms_build,self.gms_build.rsplit(".", 1)[0], self.vshpere_hypervisor), timeout=200)
        self.step.genStep("get vm-id")
        id = self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/getallvms | grep %s" % self.vm_name)
        self.clear_buffer(hypervisor_sess)
        logger.info(id)
        vm_id = re.findall(r"\d+\s+%s" % self.vm_name, id)
        self.vm_id = vm_id[0].split(" ")[0]
        self.step.genStep("config MAC addres of VM from ESXi hypervisor")
        out = self.vshpere_hypervisor_sess.execute(
            "./vmfs/volumes/datastore1/setMACUsedByItestScripts/setMAC.sh %s %s" % (self.vm_name, self.mac_address),
            timeout=10)
        self.clear_buffer(hypervisor_sess)
        logger.info(out)
        assert_true("successfully" in out)
        self.step.genStep("grep for mac address")
        response = self.vshpere_hypervisor_sess.execute(
            "cat /vmfs/volumes/datastore1/%s/%s.vmx | grep 'ethernet0.address '" % (self.vm_name, self.vm_name))
        assert_true(self.mac_address in response, "mac not configured")
        logger.info(self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.getstate %s" % self.vm_id))
        time.sleep(3)
        logger.info(self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.on %s" % self.vm_id))
        time.sleep(30)
        power = self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.getstate %s" % self.vm_id)
        assert_true("on" in power, "not powered on")
        time.sleep(120)

    def remove_vm_on_esxi67_hypervisor(self):
        try:
            self.step.genStep("Removing GMS VM on ESXi67")
            if self.vm_id is None:
                self.step.genStep("get vm-id")
                id = self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/getallvms | grep %s" % self.vm_name)
                logger.info(id)
                if self.vm_name in id:
                    vm_id = re.findall(r"\d+\s+%s" % self.vm_name, id)
                    self.vm_id = vm_id[0].split(" ")[0]
            logger.info(self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.off %s" % self.vm_id))
            time.sleep(10)
            unregister = self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/unregister %s" % self.vm_id)
            logger.info(unregister)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.vshpere_hypervisor_sess.execute("rm -rf /vmfs/volumes/datastore1/%s*" % self.vm_name)
            time.sleep(10)
            self.step.genStep("Removing ova Image")
            self.clear_buffer(self.windows_sess)
            self.windows_sess.execute("rd /s /q c:\download\orchestrator\%s" % self.gms_build,timeout=10)
            time.sleep(30)
            self.step.genStep("verify clean up of vm on hypervisor")
            assert_false(self.vm_name in self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/getallvms | grep %s" % self.vm_name))

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.remove_orchestrator_from_portal()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_vm_on_esxi67_hypervisor()
            self.windows_sess.close()
            self.vshpere_hypervisor_sess.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()
