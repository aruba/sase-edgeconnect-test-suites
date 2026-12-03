import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from retry import retry
from templates.vxoa.system_gms_virtual_deployments_temp import SystemGmsVirtualDeploymentsTemp
import lab_credentials


pytestmark = [
    pytest.mark.system_gms_virtual_deployment_test_centos,
    pytest.mark.test_06_xenserver_gms_deployment_centos
]
class Test06xenserverGMSDeplyoment(SystemGmsVirtualDeploymentsTemp, TestCase):
    """
    : GMS Virtual Deployment on xenserver.
    Description:Create GMS on KVM using xe commands and verify and delete VM on Hypervisor.
    Supported Version: All
    author: jkumar

    Steps:
    1. Create VM on xenserver with name GMS.
    2. Config portal and account details on gms.
    3. verify the portal connection deatils.
    4. Remove GMS VM on Centos hypervisor.

    """

    def setUp(self):
        self.init()
        self.xenserver = ["xenserver"]
        self.xenserver_info = createSpecificTgInfos(tgs_name=self.xenserver, params_match_rule='full')
        self.xenserver_sess = self.xenserver_info[0]['tgsess']
        self.tg_name = ['tg1-fc14']
        self.tg_info = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.jump_host_session = self.tg_info[0]['tgsess']
        self.gms_details['mgmt_addr'] = self.tb_params["XEN_SERVER_8_1_IP_ADDR"]
        self.mac_address = self.tb_params["XEN_SERVER_8_1_MAC_ADDR"]

    def test_06_xenserver_gms_deployment(self):
        self.step.genStep("test to create and verify gms on hypervisor %s" % self.xenserver_info[0]['mgmt_addr'])
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'], connection_expected=False)
        self.create_gms_vm_on_xenserver_hypervisor(self.xenserver_sess)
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
        assert_true(data8 == self.xen)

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

        # data18, data181, data182, data183 = self.verify_orch_setup_options(self.vm_sess, vm_platform='xen')
        # assert_true(self.operating_system_rocky_linux in data18)
        # assert_true(self.operating_system_rocky_linux in data181)
        # assert_true(self.operating_system_rocky_linux in data182)
        # assert_true(self.operating_system_rocky_linux in data183)

    def create_gms_vm_on_xenserver_hypervisor(self,hypervisor_sess):
        """
            create vxoa vm from xenserver using CLI commands
        """
        hypervisor_sess.execute("cd /root")
        hypervisor_sess.execute("mkdir %s" % self.gms_build)
        hypervisor_sess.execute("cd %s" % self.gms_build)
        self.step.genStep("Downloading Image")
        hypervisor_sess.execute(
            ("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/%s/Orchestrator-%s.xva") % (
                self.gms_build, self.gms_build.rsplit(".", 1)[0]),timeout=400)
        self.clear_buffer(hypervisor_sess)
        self.step.genStep("creating GMS VM")
        hypervisor_sess.execute("xe vm-import filename=/root/%s/Orchestrator-%s.xva force=true sr-uuid=cdb5ea4c-4793-83d8-8ffc-50f4defa2bc9 preserve=true network-uuid=1ee90e62-3738-b717-9866-ea9df2186955 mac=%s" % (self.gms_build, self.gms_build.rsplit(".", 1)[0],self.mac_address),timeout=600)
        # time.sleep(300)
        vm_state = hypervisor_sess.execute("xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0])
        if "running" in vm_state:
            hypervisor_sess.execute("xe vm-shutdown vm=Orchestrator-%s force=true" % self.gms_build.rsplit(".", 1)[0])
        vm_uuid, vif_uuids = self.get_vif_uuid(hypervisor_sess)
        self.step.genStep("Destroying the default network as for Xenserver Hypervisor")
        for vif_uuid in vif_uuids:
            hypervisor_sess.execute("xe vif-destroy uuid=%s" % vif_uuid)
        self.step.genStep("starting GMS VM")
        hypervisor_sess.execute("xe vif-create vm-uuid=%s network-uuid=1ee90e62-3738-b717-9866-ea9df2186955 mac=%s device=0" % (vm_uuid, self.mac_address), timeout=30)
        time.sleep(60)
        hypervisor_sess.execute("xe vm-start vm=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0])
        time.sleep(120)
        self.clear_buffer(hypervisor_sess)
        logger.info(hypervisor_sess.execute("xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0]))

    @retry(Exception, delay=20, tries=10)
    def get_vif_uuid(self, hypervisor_sess):
        try:
            self.clear_buffer(hypervisor_sess)
            out = hypervisor_sess.execute("xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0],
                                          timeout=130)
            logger.info(out)
            self.step.genStep("Extracting vm-uuid for creating VM ")
            vm_uuid = out.split("\r\n")[0].rsplit(": ")[1]
            logger.info("vm_uuid-%s" % vm_uuid)
            self.clear_buffer(hypervisor_sess)
            time.sleep(20)
            vif_uuids = hypervisor_sess.execute("xe vif-list vm-uuid=%s" % vm_uuid, timeout=130)
            logger.info(vif_uuids)

            # vif_uuid = uuid.split("\r\n")[0].rsplit(": ")[1]
            vif_uuid_list = [uuid.split()[-1] for uuid in vif_uuids.split("\n") if uuid.startswith("uuid")]
            logger.info("vif_uuids: {}".format(vif_uuid_list))
            self.clear_buffer(hypervisor_sess)
            return vm_uuid, vif_uuid_list
        except Exception as error:
            logger.info(error)
            raise

    def remove_gms_vm_on_xenserver_hypervisor(self,hypervisor_sess):
        try:
            self.step.genStep("Removing GMS VM on Xevserver")
            hypervisor_sess.execute("xe vm-shutdown vm=Orchestrator-%s force=true" % self.gms_build.rsplit(".", 1)[0])
            hypervisor_sess.execute("xe vm-uninstall vm=Orchestrator-%s force=true" % self.gms_build.rsplit(".", 1)[0])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep("removing GMS image")
            hypervisor_sess.execute("rm -rf /root/%s" % self.gms_build)
            self.clear_buffer(hypervisor_sess)
            logger.info(hypervisor_sess.execute("xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0]))

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.remove_orchestrator_from_portal()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_gms_vm_on_xenserver_hypervisor(self.xenserver_sess)
            self.xenserver_sess.close()
            self.jump_host_session.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()