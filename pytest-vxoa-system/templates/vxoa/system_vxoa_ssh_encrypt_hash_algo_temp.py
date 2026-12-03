import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import gmsCliHelper

class SystemVxoaSshEncryptHashAlgoTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for ssh encryption and hash algo testcases

    author: mchavda
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.BIO1 = self.drive_data["BIO"][0]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.snat_ip = self.drive_data['snat_ip']
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        #self.tgs_name = [self.traffic_src1, self.traffic_src2, self.traffic_dst1, self.traffic_dst2]
        self.tgs_name = [self.traffic_src1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        # self.dst_sess1 = self.tgs[1]['tgsess']
        # self.all_dst_sess.append(self.dst_sess1)
        # self.dst_ip1 = self.tgs[1]['datapath_ip']

        self.gms_session = gmsCliHelper.createGmsCliSession()
        self.nepks = [self.getApplianceID(self.sp1['name']), self.getApplianceID(self.sp2['name'])]
        self.cipher_ctr = self.drive_data['cipher_ctr']
        self.cipher_cbc = self.drive_data['cipher_cbc']
        self.cipher_gcm = self.drive_data['cipher_gcm']
        self.vxoa_beyond9420 = compareApplianceVersion(self.allspsessions[0], (lab_credentials.get('ip_0431')))
        self.non_default_ciphers = self.drive_data['non_default_ciphers']
        self.default_macs = self.drive_data['default_macs']
        self.non_default_macs = self.drive_data['non_default_macs']
        self.default_kex = self.drive_data['default_kex']
        self.non_default_kexs = self.drive_data['non_default_kex']
        self.ssh_server_str = self.drive_data['ssh_server_str']
        self.default_ciphers = self.cipher_ctr
        if self.vxoa_beyond9420:
            self.default_ciphers = [*self.cipher_cbc,*self.cipher_gcm]
            self.default_macs = self.drive_data['default_macs_9.4.2']
            self.default_kex = self.drive_data['default_kex_9.4.2']
        self.vlan_inf = self.drive_data['vlan_inf']
        self.sp1_lan0_ip = self.tb_params['ecva-lan0']
        self.sp1_wan0_ip = self.tb_params['ecva-wan0']
        #self.sp2_lan0_ip = self.tb_params['ecvb-lan0']

        self.init()  # Testcase specific init will override this
        self.beyond911 = compareApplianceVersion(self.allspsessions[0], "9.1.1")
        self.step.genInfo("Completed Initial setup")

    def sshServerConfig(self, session, ciphers):
        """
        ciphers: list of cipher suites ex: [aes256-ctr,aes192-ctr,aes128-ctr]
        type: list
        """
        self.step.genStep("Configure ssh server")
        cmd = "ssh server encryption-algos"
        for cipher in ciphers:
            cmd += ' '+cipher
        self.step.genInfo(cmd)
        self.step.genInfo("CMD: {}".format(cmd))
        ret = session.execute('conf t')
        self.step.genInfo(ret)
        # After configuring ssh server algo, Active sessions will expire
        # Need to do ssh again to get into appliance cli
        ret = session.execute(cmd)
        self.step.genInfo(ret)

    def sshServerMacsConfig(self, session, macs):
        """
        macs: list of hmacs algo ex: [hmac-sha1,hmac-sha2-256,hmac-sha2-512]
        type: list
        """
        self.step.genStep("Configure ssh server mac algo")
        cmd = "ssh server mac-algos"
        for mac in macs:
            cmd += ' '+mac
        self.step.genInfo(cmd)
        self.step.genInfo("CMD: {}".format(cmd))
        ret = session.execute('conf t')
        self.step.genInfo(ret)
        # After configuring ssh server macs algo, Active sessions will expire
        # Need to do ssh again to get into appliance cli
        ret = session.execute(cmd)
        self.step.genInfo(ret)


    def sshServerKexConfig(self, session, kexs):
        """
        Key exchange algo: list of algo ex: [diffie-hellman-group1-sha1, diffie-hellman-group14-sha1,
        diffie-hellman-group14-sha256,diffie-hellman-group16-sha512,diffie-hellman-group18-sha512,
        diffie-hellman-group-exchange-sha1,diffie-hellman-group-exchange-sha256,ecdh-sha2-nistp256,
        ecdh-sha2-nistp384,ecdh-sha2-nistp521,curve25519-sha256,curve25519-sha256@libssh.org]
        type: list
        """
        self.step.genStep("Configure ssh server key exchange algo")
        cmd = "ssh server key-exchange-algos"
        for kex in kexs:
            cmd += ' '+kex
        self.step.genInfo(cmd)
        self.step.genInfo("CMD: {}".format(cmd))
        ret = session.execute('conf t')
        self.step.genInfo(ret)
        # After configuring ssh server key exchange algo, Active sessions will expire
        # Need to do ssh again to get into appliance cli
        ret = session.execute(cmd)
        self.step.genInfo(ret)

    def verifySshServerConfig(self, sp=None, ciphers=None):
        self.step.genStep("Verify SSH server Ciphers on appliance")
        if sp is None:
            sp = self.allspsessions[0]
        data_activeDomains = sp.execute("show ssh server")
        domains_data = data_activeDomains.split('\n')
        flag = []
        for line in domains_data:
            if self.ssh_server_str[0] in line:
                for en in ciphers:
                    if en in line:
                        self.step.genInfo("SSH server Ciphers: {} found".format(en))
                        flag.append(True)

        assert_true(all(flag) and len(flag) == len(ciphers))

    def verifySshServerHostKey(self, sp=None):
        self.step.genStep("show ssh server host-keys")
        return sp.execute("show ssh server host-keys")

    def verifySshClient(self, sp=None):
        self.step.genStep("show ssh client")
        return sp.execute("show ssh client")

    def verifySshServerMacs(self, sp=None, macs=None):
        self.step.genStep("Verify SSH server MACs on appliance")
        if sp is None:
            sp = self.allspsessions[0]
        data_activeDomains = sp.execute("show ssh server")
        domains_data = data_activeDomains.split('\n')
        flag = []
        for line in domains_data:
            if self.ssh_server_str[1] in line:
                for en in macs:
                    if en in line:
                        self.step.genInfo("SSH server MACs: {} found".format(en))
                        flag.append(True)
        assert_true(all(flag) and len(flag) == len(macs))

    def verifySshServerKex(self, sp=None, kexs=None):
        self.step.genStep("Verify SSH server KexAlgos on appliance")
        if sp is None:
            sp = self.allspsessions[0]
        data_activeDomains = sp.execute("show ssh server")
        domains_data = data_activeDomains.split('\n')
        flag = []
        for line in domains_data:
            if self.ssh_server_str[2] in line:
                for en in kexs:
                    if en in line:
                        self.step.genInfo("SSH server KexAlgos: {} found".format(en))
                        flag.append(True)
        assert_true(all(flag) and len(flag) == len(kexs))

    def sshLogInToAppliance(self, session, sp, cipher=None, hash_alog=None, timeout=30, cipher_error=False, mac_error=False):
        self.step.genStep('SSH to appliance from tg or wanem with supported cipher suite and hash algo')
        cmd = "sshpass -p {0} ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no {1}@{2}".format(sp['password'], sp['login'], sp['mgmt_addr'])
        if cipher is not None:
            cmd += " -c {0}".format(cipher)
        if hash_alog is not None:
            cmd += " -m {0}".format(hash_alog)
        self.step.genInfo(cmd)
        output = session.execute(cmd, timeout=timeout)
        if cipher_error:
            self.step.genInfo(output)
            assert_true(self.verifyCipherErrorPrompt(output))
        elif mac_error:
            self.step.genInfo(output)
            assert_true(self.verifyMacErrorPrompt(output))
        else:
            self.verifyPrompt(sp, output)
            time.sleep(5)
            ret = session.execute('en', timeout=timeout)
            self.step.genInfo("CLI: %s" % ret)
            assert_true('{} #'.format(sp['name']) in ret)

    def sshLogOutToAppliance(self, session):
        self.step.genInfo("Exit ssh")
        session.execute('exit', timeout=10)

    def verifyPrompt(self, sp, output):
        lines = output.split('\n')
        flag = False
        if '{} >'.format(sp['name']) in lines[-1]:
                flag = True
        if flag:
            self.step.genInfo("Successfully logged in")

    def verifyCipherErrorPrompt(self, output):
        lines = output.split('\n')
        for line in lines:
            if 'no matching cipher found' in line:
                return True
        return False

    def verifyMacErrorPrompt(self, output):
        lines = output.split('\n')
        for line in lines:
            if 'no matching MAC found' in line:
                return True
        return False

    def updateMGMTServices(self, applianceName, service='sshd', srcinterface='any'):
        self.step.genStep("Update management service sshd interface")
        ###
        # updateMGMTServices(applianceName, sshd="lan0", netflow="mgmt0")
        ###
        mgmt_config = self.getMgmtServices(applianceName)
        mgmt_config[service].update({"srcinf": srcinterface})
        nepk = self.getApplianceID(applianceName)
        postGmsRestSession(GmsRestURL.MGMT_SERVICES % nepk, mgmt_config)
        time.sleep(10)

    def getMgmtServices(self, applianceName):
        """
        Get Mgmt Services
        """
        nepk = self.getApplianceID(applianceName)
        results = getGmsRestSession(GmsRestURL.MGMT_SERVICES % nepk)
        return results

    def addloopback(self, sp, inf, ipaddr, mask, admin=True, label="", zone=None):
        self.step.genStep("Add loopback interfacce")
        data_loopback = {inf: {"nmask": mask, "zone": zone, "admin": admin, "label": label, "ipaddr": ipaddr}}
        nepk = self.getApplianceID(sp['name'])
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % nepk, data_loopback)
        self.step.genInfo(ret)

    def deleteLoopback(self, sp):
        self.step.genStep("Delete loopback interfacce")
        nepk = self.getApplianceID(sp['name'])
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % nepk, {})
        self.step.genInfo(ret)

    def configureVlanOnTg(self, tg, vlan_id, tg_vlan_ip, sp_vlan_ip):
        self.step.genStep("Configure vlan 100 for eth1 interface on TG")
        tg.execute('sudo modprobe 8021q')
        tg.execute('lsmod | grep 8021q')
        tg.execute('sudo vconfig add eth1 %s' % vlan_id)
        tg.execute('ifconfig eth1.%s %s/24 up' % (vlan_id, tg_vlan_ip))
        tg.execute('route add default gw %s eth1.%s' % (sp_vlan_ip, vlan_id))

    def removeVlanOnTg(self, tg, vlan_id, sp_vlan_ip):
        self.step.genStep("Remove vlan 100 for eth1 interface on TG")
        tg.execute('route del default gw %s eth1.%s' % (sp_vlan_ip, vlan_id))
        tg.execute('sudo vconfig rem eth1.%s' % vlan_id)

    def configureVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_ip, sp_vlan_ip):
        self.step.genStep("Configure vlan 100 for eth1 interface on wanem")
        wanem_sess.execute('sudo modprobe 8021q')
        wanem_sess.execute('lsmod | grep 8021q')
        wanem_sess.execute('sudo vconfig add eth1 %s' % vlan_id)
        wanem_sess.execute('ifconfig eth1.%s %s/24 up' % (vlan_id, wanem_vlan_ip))
        self.step.genStep("Add static route on Wanem")
        wanem_sess.execute('route add %s gw %s eth1.%s' % (sp_vlan_ip, wanem_vlan_ip, vlan_id))
        #tg.execute('ip route add <redacted-ip> via <redacted-ip> dev eth1.100')

    def removeVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_ip, sp_vlan_ip):
        self.step.genStep("Remove static route on Wanem")
        wanem_sess.execute('route del %s gw %s eth1.%s' % (sp_vlan_ip, wanem_vlan_ip, vlan_id))
        #tg.execute('ip route del <redacted-ip> via <redacted-ip> dev eth1.100')
        self.step.genStep("Remove vlan 100 for eth1 interface on TG")
        wanem_sess.execute('sudo vconfig rem eth1.%s' % vlan_id)

    def recreateAllSpSession(self):
        self.step.genStep("Recreating appliance session and assign it to allspsessions variable")
        time.sleep(10)
        self.allspsessions = list()
        for sp in self.sps:
            self.allspsessions.append(ApplianceSession(sp))

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface='any')
            self.after()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
