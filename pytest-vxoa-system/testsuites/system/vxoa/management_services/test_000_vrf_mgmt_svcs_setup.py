import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import os, sys
import logging


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_ssh,
    pytest.mark.systemtest_vrf_mgmtsvcs_netflow,
    pytest.mark.systemtest_vrf_mgmtsvcs_syslog,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmp,
    pytest.mark.systemtest_vrf_mgmtsvcs_ntp,
    pytest.mark.systemtest_vrf_mgmtsvcs_radius_tacacs,
    pytest.mark.test_000_vrf_mgmt_svcs_setup
]
class TestVrfMgmtSvcsSetup(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56510: setup for vrf management services all testcases
    features: management services
    author: rbaranwal
    """
    def init(self):
        self.wanemsession = createWanemCliSession()
        self.localtg1sess = createSpecificTgInfos([self.local_tg1], 'full')[0]["tgsess"]
        self.localtg2sess = createSpecificTgInfos([self.local_tg2], 'full')[0]["tgsess"]
        self.localtg3sess = createSpecificTgInfos([self.local_tg3], 'full')[0]["tgsess"]
        self.remotetg1sess = createSpecificTgInfos([self.remote_tg1], 'full')[0]["tgsess"]
        self.remotetg2sess = createSpecificTgInfos([self.remote_tg2], 'full')[0]["tgsess"]
        self.remotetg3sess = createSpecificTgInfos([self.remote_tg3], 'full')[0]["tgsess"]

    def test_000_vrf_mgmt_svcs_setup(self):
        self.add_interfacelabel()
        self.add_segments()
        self.add_zones()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        cmd = "route add default gw " + self.eth0_gateway
        self.wanemsession.execute(cmd)
        self.restartNTPserver([self.wanemsession, self.localtg1sess, self.localtg2sess, self.localtg3sess, self.remotetg1sess, self.remotetg2sess, self.remotetg3sess])
        self.step.genInfo("Configure ntp alarm check interval to 1min, instead of default value 15min.")
        spsess = self.spsession[self.sp1['name']]
        self.configure_NTP_alarm_time(spsess, 1)
        self.__copy_radius_tacacs_files_from_repo_to_tg()

    def __copy_radius_tacacs_files_from_repo_to_tg(self):
        self.step.genInfo("It is pre-requisite that Radius and TACACS+ are installed on tga")
        path = os.path.dirname(sys.modules[self.__class__.__module__].__file__)
        path = os.path.join(path, 'config_files')

        self.tga = createSpecificTgInfos([self.local_tg1], 'full')[0]
        self.tga_name = self.tga['name']
        self.tga_mgmt_addr = self.tga['mgmt_addr']
        self.tga_sess = self.tga['tgsess']
        tga_root_password = self.tga['password']
        
        from_file = "%s/%s_raddb_clients.conf" % (path, 'tga')
        to_file = "/etc/raddb/clients.conf"
        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.tga_name, to_file))
        cmd1 = "sshpass -p %s scp -r %s root@%s:%s" % (tga_root_password, from_file, self.tga_mgmt_addr, to_file)
        exit_status1 = os.system(cmd1)
        if exit_status1:  # Non-zero exit status means copying has failed
            logging.exception("Copying file %s to %s as %s failed" % (from_file, self.tga_name, to_file))
            logging.exception("Exit code: %s" % os.WEXITSTATUS(exit_status1))
            sys.exit(1)
        from_file = "%s/%s_raddb_users" % (path, 'tga')
        to_file = "/etc/raddb/users"
        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.tga_name, to_file))
        cmd2 = "sshpass -p %s scp -r %s root@%s:%s" % (tga_root_password, from_file, self.tga_mgmt_addr, to_file)
        exit_status2 = os.system(cmd2)
        if exit_status2:  # Non-zero exit status means copying has failed
            logging.exception("Copying file %s to %s as %s failed" % (from_file, self.tga_name, to_file))
            logging.exception("Exit code: %s" % os.WEXITSTATUS(exit_status2))
            sys.exit(1)
        
        from_file = "%s/%s_tac_plus.conf" % (path, 'tga')
        to_file = "/etc/tac_plus.conf"
        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.tga_name, to_file))
        cmd3 = "sshpass -p %s scp -r %s root@%s:%s" % (tga_root_password, from_file, self.tga_mgmt_addr, to_file)
        exit_status3 = os.system(cmd3)
        if exit_status3:  # Non-zero exit status means copying has failed
            logging.exception("Copying file %s to %s as %s failed" % (from_file, self.tga_name, to_file))
            logging.exception("Exit code: %s" % os.WEXITSTATUS(exit_status3))
            sys.exit(1)

        logging.info("radiusd service on %s could be in failed state with error server.pem: verification failed, "
                     "following are the workaround steps" % self.tga_name)
        logging.info("cd /etc/raddb/certs && make destroycerts")
        cmd = "sshpass -p %s ssh root@%s 'cd /etc/raddb/certs && make destroycerts'" % (tga_root_password, self.tga_mgmt_addr)
        os.system(cmd)
        time.sleep(5)
        logging.info("Waiting for 120 seconds after applying workaround steps above")
        time.sleep(120)

        self.step.genStep("Restart radiusd service on %s" % self.tga_name)
        self.tga_sess.execute("systemctl restart radiusd")
        
        self.step.genStep("Restart tac_plus service on %s" % self.tga_name)
        self.tga_sess.execute("systemctl restart tac_plus")
        self.tga_sess.close()
        
