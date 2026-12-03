from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL
import time

class System(ApplianceMgmt):
    def __init__(self):
        super(System, self).__init__(["Configuration", "System"])
        self.el = self.be.el['vxoa_conf_system']
    
    def switchToHome(self):
        self.menu.select()
        time.sleep(7)
    
    def parseSystemRest(self, other_app='no'):
        rest1 = applianceGet(RestURL.SYSTEM, other_app)
        rest2 = applianceGet(RestURL.SYSTEM_INFO, other_app)
        rest3 = applianceGet(RestURL.SNMP, other_app)
        #rest4 = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG, other_app)
        rest5 = applianceGet(RestURL.SCALARS, other_app)
        rest6 = applianceGet(RestURL.WANNEXTHOPHEALTH_CONFIG, other_app)
        rest7 = applianceGet(RestURL.DNSCACHE_CONFIG, other_app)
        result = {}
        result[self.el['inputbox def_contact']] = rest3['syscontact']
        result[self.el['inputbox def_location']] = rest3['syslocation']
        result[self.el['inputbox def_metric']] = str(rest1['auto_subnet']['add_local_metric'])
        result[self.el['inputbox def_retry_count']] = str(rest6['retry_count'])
        result[self.el['inputbox def_interval']] = str(rest6['interval'])
        result[self.el['inputbox def_holddown_count']] = str(rest6['hold_down_count'])
        result[self.el['inputbox def_auto_reclassify']] = str(rest1['auto_pol_lookup_intvl'])

        result[self.el['checkbox def_ipid_opt']] = rest1['auto_ipid']
        result[self.el['checkbox def_tcp_opt']] = rest1['auto_syn']
        result[self.el['checkbox def_auto_subnet']] = rest1['auto_subnet']['self']
        result[self.el['checkbox def_add_local']] = rest1['auto_subnet']['add_local_lan']
        result[self.el['checkbox def_disk_encrypt']] = rest1['disk_encrypt_enable']
        result[self.el['checkbox def_health_check']] = rest6['enable']
        result[self.el['checkbox def_ipsec_override']] = rest1['ipsec_override']
        result[self.el['checkbox def_bridge_loop_test']] = rest1['bridge_loop_test']
        #result[self.el['checkbox def_saas_opt']] = rest4['enable']
        result[self.el['checkbox def_igmp_snooping']] = rest1['igmp_snooping']
        result[self.el['select def_nm_mode']] = 'ram' if rest1['nm_media'] else 'ram and disk'
        result[self.el['select def_excess_flow']] = rest1['excess_flow']['policy']
        result[self.el['select def_flows_and_tunnel_failure']] = rest1['dpc']['tunfail']
        result[self.el['text def_info_model']] = rest2['model']
        result[self.el['text def_info_serial']] = rest2['serial'].replace('-', '')
        result[self.el['text def_info_type']] = 'ram' if rest5['isNMInDisklessMode'] else 'ram and disk'
        result[self.el['checkbox def_pass_through']] = rest1['passthru_to_sender']
        result[self.el['checkbox def_dnshttpsnooping']] = rest7['http']
        result[self.el['inputbox def_quiescenttunnel']] = str(rest1['quies_tun_ka_intvl'])
        result[self.el['inputbox def_udpflowtimeout']] = str(rest1['udp_inact_time'])
        result[self.el['inputbox def_max_tcp_mss']] = str(rest1['max_tcp_mss'])
        return result
