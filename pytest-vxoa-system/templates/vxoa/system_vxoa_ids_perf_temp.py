from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancerestsession import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from api.common.vrcli import *
from pprint import pprint
import re
from io import StringIO

import ipaddress
import lab_credentials
# import re
# from __future__ import unicode_literals


class SystemVxoaIDSPerfTemp(SystemVxoaTemp, FlowsHelpers):
    """
    This is a template for IDS Performance Verification testcases.
    author: lab_user
    """

    def init(self):
        pass

    def setUp(self):
        self.base_init() 
        self.interfaces = {}
        self.labels = {}
        self.gms_rest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp_names= self.drive_data['sp_names']
        self.sp1_name = self.sp_names[0]
        self.sp2_name = self.sp_names[1]
        for i in range(len(self.sps)):
            if self.sps[i]['name'] == self.sp1_name:
                self.sp1 = self.sps[i]
            elif self.sps[i]['name'] == self.sp2_name:
                self.sp2 = self.sps[i]
        self.sps = [self.sp1, self.sp2]
        self.spsessions = [ApplianceSession(x) for x in [self.sp1, self.sp2]]
        self.sp1session = self.spsessions[0]
        self.sp2session = self.spsessions[1]

        self.BIO1 = self.drive_data["BIO"][0]
        for sp in self.sps:
            self.interfaces[sp['name']] = self.drive_data['%s_dep_interfaces' % sp['name']]
            self.labels[sp['name']] = self.drive_data['%s_dep_labels' % sp['name']]
        self.zones = self.drive_data['dep_zones']
        self.fwmodes = self.drive_data['dep_fwmodes']

        #self.exp_tunnel_count = int(self.drive_data['exp_tunnel_count'][0])
        self.rtmap_default = "default_rtmap_to_subsh"

        self.perfv_sp1_lan0_param_name = self.drive_data['perfv_sp1_lan0_param_name'][0]
        self.perfv_sp1_wan0_param_name = self.drive_data['perfv_sp1_wan0_param_name'][0]
        self.perfv_sp2_lan0_param_name = self.drive_data['perfv_sp2_lan0_param_name'][0]
        self.perfv_sp2_wan0_param_name = self.drive_data['perfv_sp2_wan0_param_name'][0]
        self.sp1_lan0_ip = self.tb_params[self.perfv_sp1_lan0_param_name]
        self.sp1_wan0_ip = self.tb_params[self.perfv_sp1_wan0_param_name]
        self.sp2_lan0_ip = self.tb_params[self.perfv_sp2_lan0_param_name]
        self.sp2_wan0_ip = self.tb_params[self.perfv_sp2_wan0_param_name]
 
        self.num_cpu = int(self.drive_data['num_cpu'][0])
        self.suricata_cpu_threshold = int(self.drive_data['suricata_cpu_threshold'][0])
        self.cpu1_threshold = int(self.drive_data['cpu1_threshold'][0])
        self.transaction_tolerance = int(self.drive_data['transaction_tolerance'][0])
        self.server_side_error_tolerance = int(self.drive_data['server_side_error_tolerance'][0])
        self.tb_name = os.environ['PYUNIT_TESTBED']
        self.spirent_tag = self.tb_params['spirent_tag']
        self.spirent_portA = self.tb_params['SPIRENT_A_PORT']
        self.spirent_portB = self.tb_params['SPIRENT_B_PORT']
        self.spirent_to_tb_connect_server = self.drive_data['spirent_to_tb_connect_server'][0]
        self.spirent_connect_srv_username = self.drive_data['spirent_connect_srv_username'][0]
        self.spirent_connect_srv_password = self.drive_data['spirent_connect_srv_password'][0]

        self.tunnel_name = "T0"

        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def set_label(self, data={}):
        if data == {}:
            data={"wan":{"1":{"name":"MPLS","active":'True',"topology":0}, "2":{"name":"Internet","active":'True',"topology":0},
                         "3":{"name":"LTE","active":'True',"topology":0}, "6":{"name":"MPLS1","active":'True',"topology":0},
                         "7":{"name":"INET1","active":'True',"topology":0}, "8":{"name":"MPLS2","active":'True',"topology":0},
                         "9":{"name":"INET2","active":'True',"topology":0}},
                  "lan":{"4":{"name":"Voice","active":'True',"topology":0}, "5":{"name":"Data","active":'True',"topology":0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        self.step.genInfo("Waiting for 90 seconds for labels to get pushed to appliances")
        time.sleep(90)

    def set_label_sp(self, sp, data=None):
        if data == None:
            data={"wan":{"1":"MPLS", "2":"Internet", "3":"LTE", "6":"MPLS1", "7":"INET1", "8":"MPLS2", "9":"INET2"},
                  "lan":{"4":"Voice", "5":"Data"}}
        appliancePostBySp(RestURL.INTERFACES_LABELS, data, sp)
        time.sleep(5)

    def get_label_ids(self, labels=None):
        '''
        This method is used to get the label ids for label names
        :param labels: list of label names
        '''
        int_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        lan_labels = int_labels["lan"]
        wan_labels = int_labels["wan"]
        label_ids = []
        for label in labels:
            for label_id, label_info in list(lan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
            for label_id, label_info in list(wan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
        return label_ids


    def parse_top(self, spsession, pr_list=None):
        applianceCliToShell(spsession)
        output = spsession.execute('top -b -n 1 1')
        #output = spsession.execute('1')
        #spsession.execute('q')
        #logging.info("output is %s" % output)
        results = {}
        cpu = {}
        for i in range(self.num_cpu):
            cpu[i] = {}
        for i in range(self.num_cpu):
            result_cpu = re.search("Cpu%s +: +([0-9\.]+) us, +([0-9\.]+) sy" % i, output, re.DOTALL)
            cpu[i]['us'] = float(result_cpu.group(1))
            cpu[i]['sy'] = float(result_cpu.group(2))
            cpu[i]['total'] = cpu[i]['us'] + cpu[i]['sy']
        results['cpu'] = cpu

        result_mem = re.search("MiB Mem +: +([0-9\.]+) total, +([0-9\.]+) free, +([0-9\.]+) used, +([0-9\.]+) buff/cache", output, re.DOTALL)
        mem_total = result_mem.group(1)
        mem_free = result_mem.group(2)
        mem_used = result_mem.group(3)
        mem_buff_cache = result_mem.group(4)
        result_swap_mem = re.search("MiB Swap *: +([0-9\.]+) total, +([0-9\.]+) free, +([0-9\.]+) used\. +([0-9\.]+) avail Mem", output, re.DOTALL)
        swap_total = result_swap_mem.group(1)
        swap_free = result_swap_mem.group(2)
        swap_used = result_swap_mem.group(3)
        swap_avail_mem = result_swap_mem.group(4)
   
        results['memory'] = {} 
        results['memory']['mem_total'] = mem_total
        results['memory']['mem_free'] = mem_free
        results['memory']['mem_used'] = mem_used
        results['memory']['mem_buff_cache'] = mem_buff_cache
        results['memory']['swap_total'] = swap_total
        results['memory']['swap_free'] = swap_free
        results['memory']['swap_used'] = swap_used
        results['memory']['swap_avail_mem'] = swap_avail_mem 

        result = re.search(r"^[\w\W]*?\n( +PID.*COMMAND)(.*)", output.decode(), re.DOTALL)
        header_line = result.group(1)
        #print(header_line)
        data = result.group(2)

        import pandas as pd
        df = pd.read_fwf( StringIO(data)
            , colspecs = [(0,5), (6,16), (16,18), (19,22), (23,30), (31,37), (38,44), (45,46), (47,52), (53,57), (58,67), (68,999) ]
            , names    = ['PID', 'USER',    'PR',    'NI',  'VIRT',   'RES',   'SHR',     'S',  '%CPU',  '%MEM', 'TIME+', 'COMMAND']
        )

        #print(df.to_dict(orient='index'))
        for pr in pr_list:
            results[pr] = {}
        for pr in pr_list:
            results[pr]['cpu'] = round(df.loc[df['COMMAND'] == pr, '%CPU'].iloc[0],2)
            results[pr]['mem'] = df.loc[df['COMMAND'] == pr, '%MEM'].iloc[0]
            results[pr]['virt'] = df.loc[df['COMMAND'] == pr, 'VIRT'].iloc[0]
            results[pr]['res'] = df.loc[df['COMMAND'] == pr, 'RES'].iloc[0]
        applianceShellToCli(spsession)
        return results

    def clear_stats(self, spsession):
        applianceCliToShell(spsession)
        spsession.execute('cd /var/log/suricata/stats/')
        output = spsession.execute('rm -rf *')
        applianceShellToCli(spsession)

    def capture_pkt_drops(self, spsession):
        applianceCliToShell(spsession)
        spsession.execute('cd /var/log/suricata/stats/')
        output = spsession.execute('grep -R "capture.kernel_drops"')
        result = re.findall("capture.kernel_drops: +([0-9]+)", output, re.DOTALL)
        applianceShellToCli(spsession)
        if result:
            return result[-1]
        else:
            return 0

    def get_app_git_hash(self, spsession):
        sh_ver = spsession.execute('show version')
        result = re.search("App Git Hash: +([\w]+)", sh_ver)
        app_git_hash = result.group(1)
        return app_git_hash

    def enable_ids_with_sp_cli(self, spsession):
        app_git_hash = self.get_app_git_hash(spsession)
        applianceCliToShell(spsession)
        val = "lic_std_%s" % app_git_hash
        spsession.execute('echo %s > /etc/suricata/suricata_runtime_config.txt' % val)
        applianceShellToCli(spsession)
        spsession.execute('internal set modify - /cn/tunneld/ids/config/enable value bool false')
        spsession.execute('internal set modify - /cn/tunneld/ids/config/enable value bool true')
        time.sleep(2)
        spsession.execute('tunbug gu')

    def disable_ids_with_sp_cli(self, spsession):
        applianceCliToShell(spsession)
        spsession.execute('> /etc/suricata/suricata_runtime_config.txt')
        applianceShellToCli(spsession)
        spsession.execute('internal set modify - /cn/tunneld/ids/config/enable value bool false')
        time.sleep(2)
        spsession.execute('tunbug gu')

    def enable_ids_from_orch(self, sps, nepks=None):
        if nepks is None:
            nepks = [self.gms_rest.getAppliancesNepk(sp['name']) for sp in sps]
        logging.info("nepks is %s" % nepks)
        json_data = {
                    "enabled": nepks,
                    "disabled": []
                    }
        putGmsRestSession('ids/state', json_data)

    def disable_ids_from_orch(self, sps, nepks=None):
        if nepks is None:
            nepks = [self.gms_rest.getAppliancesNepk(sp['name']) for sp in sps]
        logging.info("nepks is %s" % nepks)
        json_data = {
                    "enabled": [],
                    "disabled": nepks 
                    }
        putGmsRestSession('ids/state', json_data)

    def is_ids_enabled(self, spsession):
        output = spsession.execute("tunbug gu")
        result = re.search('Enabled: +([0|1])', output, re.DOTALL)
        if result:
            enabled = int(result.group(1))
            return enabled
        else:
            return False
   
    def is_ids_enabled_from_orch(self, sps, nepks=None):
        if nepks is None:
            nepks = [self.gms_rest.getAppliancesNepk(sp['name']) for sp in sps]
        logging.info("nepks is %s" % nepks)
        result = getGmsRestSession('ids/state')
        logging.info("ids status from orch %s" % result)
        status = []
        for nepk in nepks:
            if nepk in result['enabled']:
                status.append(True)
            else:
                status.append(False)
        return status

    def create_tunnels(self):
        self.step.genInfo("First, delete tunnel %s if it already exists" % self.tunnel_name)
        for sp in self.sps:
            data = [self.tunnel_name]
            appliancePostBySp(RestURL.DELETEMULTIPLETUNNELS, data, sp)

        time.sleep(10)
        self.tunnel_config = {}
        self.tunnel_config[self.sp1['name']] = {
    self.tunnel_name: {
        "orch_tid": [
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0
        ],
        "presharedkey": lab_credentials.get('ipsec_psk'),
        "pkt": {
            "coalesce_wait": 0,
            "reorder_wait": 100,
            "fec_enable_str": "disable",
            "coalesce_enable": True,
            "fec_max_ratio": 10,
            "frag_enable": True,
            "fec_min_ratio": 0,
            "fec_reset_intvl": 10
        },
        "local_vrf": 0,
        "auto_mtu": True,
        "threshold": {
            "fastfail-wait-base": 150,
            "loss": 0,
            "jitter": 0,
            "latency": 0,
            "retry_count": 30,
            "fastfail": 0,
            "fastfail-wait-rtt": 2
        },
        "gms_marked": False,
        "ipsec_arc_window": "8192",
        "udp_flows": 256,
        "destination": self.sp2_wan0_ip,
        "id2": 0,
        "tag_name": "",
        "source": self.sp1_wan0_ip,
        "udp_dest_port": 4163,
        "type": "static",
        "max_bw_auto": True,
        "ipsec_enable": False,
        "ctrl_pkt": {
            "dscp": "be"
        },
        "max_bw": 4000,
        "ipsec_udp_sport": "",
        "ipsec_udp_dport": "",
        "admin": "up",
        "peername": "",
        "mtu": 1500,
        "max_bw_unshaped": False,
        "alias": self.tunnel_name,
        "min_bw": 100,
        "mode": "udp",
        "nat_mode": "none",
        "gre_proto": 2048
    }
}

        self.tunnel_config[self.sp2['name']] = {
    self.tunnel_name: {
        "min_bw": 100,
        "orch_tid": [
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0
        ],
        "pkt": {
            "coalesce_wait": 0,
            "reorder_wait": 100,
            "fec_enable_str": "disable",
            "coalesce_enable": True,
            "fec_max_ratio": 10,
            "frag_enable": True,
            "fec_min_ratio": 0,
            "fec_reset_intvl": 10
        },
        "presharedkey": lab_credentials.get('ipsec_psk'),
        "local_vrf": 0,
        "auto_mtu": True,
        "threshold": {
            "fastfail-wait-base": 150,
            "loss": 0,
            "jitter": 0,
            "latency": 0,
            "retry_count": 30,
            "fastfail": 0,
            "fastfail-wait-rtt": 2
        },
        "gms_marked": False,
        "ipsec_arc_window": "8192",
        "udp_flows": 256,
        "destination": self.sp1_wan0_ip,
        "id2": 0,
        "source": self.sp2_wan0_ip,
        "udp_dest_port": 4163,
        "type": "static",
        "max_bw_auto": True,
        "ipsec_enable": False,
        "ctrl_pkt": {
            "dscp": "be"
        },
        "max_bw": 1000000,
        "ipsec_udp_sport": "",
        "ipsec_udp_dport": "",
        "admin": "up",
        "peername": "",
        "mtu": 1500,
        "max_bw_unshaped": False,
        "alias": self.tunnel_name,
        "tag_name": "",
        "mode": "udp",
        "nat_mode": "none",
        "gre_proto": 2048
    }
}

        existing_tunnel_config = {}
        final_tunnel_config = {}
        rest_url = RestURL.TUNNELS
        for sp in self.sps:
            appliancePostBySp(rest_url, self.tunnel_config[sp['name']], sp)

        time.sleep(5)
        #logging.info("after update")
        #for sp in self.sps:
        #    existing_tunnel_config[sp['name']] = applianceGetBySp(rest_url, sp)
        #    logging.info(existing_tunnel_config[sp['name']])

    def delete_tunnels(self):
        self.tunnel_config = {}
        rest_url = RestURL.TUNNELS
        for sp in self.sps:
            appliancePostBySp(rest_url, self.tunnel_config, sp)

    def delSecurityPolicy(self, smap='map1', from_zone_id=None, to_zone_id=None, sps=[]):
        if not sps:
            sps = self.sps
        if from_zone_id is None or to_zone_id is None:
            raise Exception("Zone Ids can't be None")
        zonemap = str(from_zone_id) + "_" + str(to_zone_id)
        tail_url = "securityMaps/" + smap + "/" + zonemap
        self.step.genStep("Delete Security policy")
        list(map(lambda x: applianceRestDeleteBySp(tail_url, x), sps))

    def addRoutePolicy(self, sps=None):
        if not sps:
            sps = self.sps
        rest_url = RestURL.ROUTE_MAPS
        rest_data = { 
          "options": {
              "activeMap": "map1"
          },
          "data": {
            "map1": {
              "self": "map1",
              "prio": {
                "10": {
                  "self": 10,
                  "comment": "",
                  "gms_marked": False,
                  "match": {
                    "0": {
                      "self": 0,
                      "acl": ""
                    }
                  },
                  "set": {
                    "0": {
                      "self": 0,
                      "auto_ena": False,
                      "auto_mod": "default",
                      "auto_overlay": 0,
                      "auto_prefif": "none",
                      "down_action": "pass-through",
                      "drop_ena": False,
                      "passthru_ena": False,
                      "passthru_shape_ena": True,
                      "peer": "",
                      "tun_pri": "T0"
                    }
                  }
                }
              }
            }
          }
        }

        for sp in self.sps:
            appliancePostBySp(rest_url, rest_data, sp) 

    def copy_latest_rules(self, spsession):
        applianceCliToShell(spsession)
        spsession.execute(("sshpass -p '%s' scp lab_user@" + lab_credentials.get('ip_2257') + ":/home/kngo/Suricata_Automation/sp.rules /etc/suricata/rules/") % lab_credentials.get('suricata_scp_password'))
        spsession.execute(("sshpass -p '%s' scp lab_user@" + lab_credentials.get('ip_2257') + ":/home/kngo/Suricata_Automation/ecorg_suricata_rules.yaml /etc/suricata/") % lab_credentials.get('suricata_scp_password'))
        applianceShellToCli(spsession)

    def copy_license_file(self, spsession):
        applianceCliToShell(spsession)
        spsession.execute(("sshpass -p '%s' scp lab_user@" + lab_credentials.get('ip_2257') + ":/home2/kngo/Suricata_Automation/ECXS-ADV/ecorg_suricata_license.yaml /etc/suricata/") % lab_credentials.get('suricata_scp_password'))
        applianceShellToCli(spsession)

    def connect_spirent_to_tb(self):
        import paramiko
        hostname = self.spirent_to_tb_connect_server 
        username = self.spirent_connect_srv_username 
        password = self.spirent_connect_srv_password 
        self.step.genStep("Connect to %s and connect Spirent ports to testbed" % hostname)
        # initialize the SSH client
        client = paramiko.SSHClient()
        # add to known hosts
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            client.connect(hostname=hostname, username=username, password=password)
        except:
            logging.info("[!] Cannot connect to the SSH Server %s" % hostname)
            exit()
        command = "spspirent -v testbed connect %s //%s/%s //%s/%s" % (self.tb_name, self.spirent_tag, self.spirent_portA, self.spirent_tag, self.spirent_portB)
        stdin, stdout, stderr = client.exec_command(command)
        #err = stderr.read().decode()
        #if err:
        #    logging.info("Spirent to TB connect failed, error is %s" % err)
        #    exit()

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i,spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1,5))))
            list(map(lambda x: spsession.execute(x), cmds))
            ##spsession.execute('write memory')
        time.sleep(60)

    def parse_show_version(self, spsession):
        sh_ver = spsession.execute("show version")
        result = re.search("Release: +([A-za-z0-9\._\t ]+)", sh_ver)
        ecos_ver = result.group(1)
        result = re.search("Product model: +([A-za-z0-9\._\-\/\t ]+)", sh_ver)
        product_model = result.group(1)
        result = re.search("System memory: +([A-za-z0-9\._\-\/\t ]+)", sh_ver)
        system_memory = result.group(1)
        result = re.search("Number of CPUs: +([0-9]+)", sh_ver)
        num_cpus = result.group(1)
        retVal = {'ecos_ver': ecos_ver, 'product_model': product_model, 'system_memory': system_memory, 'num_cpus': num_cpus}
        return retVal
        
    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
