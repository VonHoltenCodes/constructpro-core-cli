#!/usr/bin/env python3
"""
Procore Commercial Construction Module
Specialized features for commercial project management
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

class CommercialProjectAnalyzer:
    """Specialized analyzer for commercial construction projects"""
    
    def __init__(self, cli_instance):
        self.cli = cli_instance
        
    # ========== Change Order Management ==========
    
    def list_change_orders(self, project_id: str) -> List[Dict]:
        """List all change orders for a project"""
        response = self.cli.api_request('GET', f'rest/v1.0/projects/{project_id}/change_orders')
        if response and response.status_code == 200:
            change_orders = response.json()
            total_impact = 0
            
            print("\n=== CHANGE ORDERS ===")
            for co in change_orders:
                amount = co.get('amount', 0)
                total_impact += amount
                
                print(f"\nCO #{co.get('number', 'N/A')}")
                print(f"  Title: {co.get('title', 'N/A')}")
                print(f"  Status: {co.get('status', 'N/A')}")
                print(f"  Amount: ${amount:,.2f}")
                print(f"  Created: {co.get('created_at', 'N/A')[:10]}")
                print(f"  Reason: {co.get('reason', 'N/A')}")
                
            print(f"\n📊 Total Change Order Impact: ${total_impact:,.2f}")
            return change_orders
        return []
    
    def analyze_change_order_trends(self, project_id: str) -> Dict:
        """Analyze change order patterns and impacts"""
        cos = self.list_change_orders(project_id)
        
        analysis = {
            'total_count': len(cos),
            'total_value': sum(co.get('amount', 0) for co in cos),
            'by_status': {},
            'by_reason': {},
            'timeline': [],
            'high_impact': []
        }
        
        for co in cos:
            # Status breakdown
            status = co.get('status', 'unknown')
            if status not in analysis['by_status']:
                analysis['by_status'][status] = {'count': 0, 'value': 0}
            analysis['by_status'][status]['count'] += 1
            analysis['by_status'][status]['value'] += co.get('amount', 0)
            
            # Reason breakdown
            reason = co.get('reason', 'unspecified')
            if reason not in analysis['by_reason']:
                analysis['by_reason'][reason] = {'count': 0, 'value': 0}
            analysis['by_reason'][reason]['count'] += 1
            analysis['by_reason'][reason]['value'] += co.get('amount', 0)
            
            # High impact COs (>$10k)
            if co.get('amount', 0) > 10000:
                analysis['high_impact'].append({
                    'number': co.get('number'),
                    'title': co.get('title'),
                    'amount': co.get('amount')
                })
        
        return analysis
    
    # ========== Work Order Management ==========
    
    def list_work_orders(self, project_id: str) -> List[Dict]:
        """List all work orders for a project"""
        response = self.cli.api_request('GET', f'rest/v1.0/projects/{project_id}/work_orders')
        if response and response.status_code == 200:
            work_orders = response.json()
            
            print("\n=== WORK ORDERS ===")
            for wo in work_orders:
                print(f"\nWO #{wo.get('number', 'N/A')}")
                print(f"  Title: {wo.get('title', 'N/A')}")
                print(f"  Status: {wo.get('status', 'N/A')}")
                print(f"  Assignee: {wo.get('assignee', {}).get('name', 'N/A')}")
                print(f"  Due Date: {wo.get('due_date', 'N/A')}")
                print(f"  Priority: {wo.get('priority', 'N/A')}")
                
            return work_orders
        return []
    
    # ========== Purchase Order Management ==========
    
    def list_purchase_orders(self, project_id: str) -> List[Dict]:
        """List all purchase orders for a project"""
        response = self.cli.api_request('GET', f'rest/v1.0/projects/{project_id}/purchase_orders')
        if response and response.status_code == 200:
            pos = response.json()
            total_committed = 0
            
            print("\n=== PURCHASE ORDERS ===")
            for po in pos:
                amount = po.get('amount', 0)
                total_committed += amount
                
                print(f"\nPO #{po.get('number', 'N/A')}")
                print(f"  Vendor: {po.get('vendor', {}).get('name', 'N/A')}")
                print(f"  Status: {po.get('status', 'N/A')}")
                print(f"  Amount: ${amount:,.2f}")
                print(f"  Created: {po.get('created_at', 'N/A')[:10]}")
                
            print(f"\n💰 Total Committed: ${total_committed:,.2f}")
            return pos
        return []
    
    def analyze_procurement_status(self, project_id: str) -> Dict:
        """Analyze procurement and spending patterns"""
        pos = self.list_purchase_orders(project_id)
        
        analysis = {
            'total_pos': len(pos),
            'total_committed': sum(po.get('amount', 0) for po in pos),
            'by_vendor': {},
            'by_status': {},
            'top_vendors': []
        }
        
        vendor_totals = {}
        
        for po in pos:
            # Status breakdown
            status = po.get('status', 'unknown')
            if status not in analysis['by_status']:
                analysis['by_status'][status] = {'count': 0, 'value': 0}
            analysis['by_status'][status]['count'] += 1
            analysis['by_status'][status]['value'] += po.get('amount', 0)
            
            # Vendor breakdown
            vendor = po.get('vendor', {}).get('name', 'Unknown')
            if vendor not in vendor_totals:
                vendor_totals[vendor] = 0
            vendor_totals[vendor] += po.get('amount', 0)
        
        # Top vendors by spend
        analysis['top_vendors'] = sorted(
            [{'name': v, 'total': t} for v, t in vendor_totals.items()],
            key=lambda x: x['total'],
            reverse=True
        )[:10]
        
        return analysis
    
    # ========== Document Review Workflow ==========
    
    def track_document_reviews(self, project_id: str) -> Dict:
        """Track document review status and pending approvals"""
        docs = self.cli.list_documents(project_id)
        
        review_status = {
            'total_documents': len(docs),
            'pending_review': [],
            'approved': [],
            'rejected': [],
            'overdue': []
        }
        
        for doc in docs:
            status = doc.get('review_status', 'pending')
            
            if status == 'pending':
                review_status['pending_review'].append({
                    'id': doc['id'],
                    'name': doc.get('name'),
                    'submitted': doc.get('created_at'),
                    'days_waiting': self._calculate_days_waiting(doc.get('created_at'))
                })
            elif status == 'approved':
                review_status['approved'].append(doc)
            elif status == 'rejected':
                review_status['rejected'].append(doc)
            
            # Check if overdue (>7 days)
            if self._calculate_days_waiting(doc.get('created_at')) > 7:
                review_status['overdue'].append(doc)
        
        return review_status
    
    def _calculate_days_waiting(self, created_date: str) -> int:
        """Calculate days since creation"""
        if not created_date:
            return 0
        try:
            created = datetime.fromisoformat(created_date.replace('Z', '+00:00'))
            return (datetime.now(created.tzinfo) - created).days
        except:
            return 0
    
    # ========== RFI Analysis ==========
    
    def analyze_rfi_response_times(self, project_id: str) -> Dict:
        """Analyze RFI response times and bottlenecks"""
        rfis = self.cli.list_rfis(project_id)
        
        analysis = {
            'total_rfis': len(rfis),
            'open_rfis': 0,
            'closed_rfis': 0,
            'avg_response_days': 0,
            'overdue_rfis': [],
            'by_assignee': {},
            'critical_rfis': []
        }
        
        response_times = []
        
        for rfi in rfis:
            status = rfi.get('status', '').lower()
            
            if status in ['open', 'pending']:
                analysis['open_rfis'] += 1
                
                # Check if overdue
                due_date = rfi.get('due_date')
                if due_date:
                    due = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
                    if due < datetime.now(due.tzinfo):
                        analysis['overdue_rfis'].append({
                            'number': rfi.get('number'),
                            'subject': rfi.get('subject'),
                            'days_overdue': (datetime.now(due.tzinfo) - due).days,
                            'assignee': rfi.get('assignee', {}).get('name')
                        })
            
            elif status == 'closed':
                analysis['closed_rfis'] += 1
                
                # Calculate response time
                created = rfi.get('created_at')
                closed = rfi.get('closed_at')
                if created and closed:
                    try:
                        c = datetime.fromisoformat(created.replace('Z', '+00:00'))
                        cl = datetime.fromisoformat(closed.replace('Z', '+00:00'))
                        response_times.append((cl - c).days)
                    except:
                        pass
            
            # Track by assignee
            assignee = rfi.get('assignee', {}).get('name', 'Unassigned')
            if assignee not in analysis['by_assignee']:
                analysis['by_assignee'][assignee] = {'count': 0, 'open': 0}
            analysis['by_assignee'][assignee]['count'] += 1
            if status in ['open', 'pending']:
                analysis['by_assignee'][assignee]['open'] += 1
            
            # Identify critical RFIs
            if rfi.get('priority') == 'high' or 'critical' in str(rfi.get('subject', '')).lower():
                analysis['critical_rfis'].append({
                    'number': rfi.get('number'),
                    'subject': rfi.get('subject'),
                    'status': status,
                    'assignee': assignee
                })
        
        # Calculate average response time
        if response_times:
            analysis['avg_response_days'] = sum(response_times) / len(response_times)
        
        return analysis
    
    # ========== Submittal Tracking ==========
    
    def track_submittal_approvals(self, project_id: str) -> Dict:
        """Track submittal approval workflow"""
        submittals = self.cli.list_submittals(project_id)
        
        tracking = {
            'total_submittals': len(submittals),
            'pending_approval': [],
            'approved': [],
            'rejected': [],
            'revise_resubmit': [],
            'approval_chains': {}
        }
        
        for submittal in submittals:
            status = submittal.get('status', '').lower()
            
            if status == 'pending':
                tracking['pending_approval'].append({
                    'number': submittal.get('number'),
                    'title': submittal.get('title'),
                    'submitted_date': submittal.get('submitted_date'),
                    'spec_section': submittal.get('spec_section')
                })
            elif status == 'approved':
                tracking['approved'].append(submittal)
            elif status == 'rejected':
                tracking['rejected'].append(submittal)
            elif 'revise' in status:
                tracking['revise_resubmit'].append(submittal)
            
            # Track approval chains
            approver = submittal.get('approver', {}).get('name', 'Unknown')
            if approver not in tracking['approval_chains']:
                tracking['approval_chains'][approver] = {
                    'approved': 0,
                    'rejected': 0,
                    'pending': 0
                }
            
            if status == 'approved':
                tracking['approval_chains'][approver]['approved'] += 1
            elif status == 'rejected':
                tracking['approval_chains'][approver]['rejected'] += 1
            elif status == 'pending':
                tracking['approval_chains'][approver]['pending'] += 1
        
        return tracking
    
    # ========== Comprehensive Project Dashboard ==========
    
    def generate_project_dashboard(self, project_id: str, output_dir: str = "project_dashboard"):
        """Generate comprehensive project dashboard for Claude analysis"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        print(f"\n📊 Generating Commercial Project Dashboard...")
        
        dashboard = {
            'project_id': project_id,
            'generated_at': datetime.now().isoformat(),
            'summary': {},
            'alerts': [],
            'metrics': {}
        }
        
        # Get project info
        response = self.cli.api_request('GET', f'rest/v1.0/projects/{project_id}')
        if response and response.status_code == 200:
            project_info = response.json()
            dashboard['project_info'] = project_info
            print("✓ Project info retrieved")
        
        # Document review status
        print("Analyzing documents...")
        doc_review = self.track_document_reviews(project_id)
        dashboard['document_review'] = doc_review
        if doc_review['overdue']:
            dashboard['alerts'].append({
                'type': 'OVERDUE_DOCUMENTS',
                'count': len(doc_review['overdue']),
                'message': f"{len(doc_review['overdue'])} documents overdue for review"
            })
        
        # RFI analysis
        print("Analyzing RFIs...")
        rfi_analysis = self.analyze_rfi_response_times(project_id)
        dashboard['rfi_analysis'] = rfi_analysis
        if rfi_analysis['overdue_rfis']:
            dashboard['alerts'].append({
                'type': 'OVERDUE_RFIS',
                'count': len(rfi_analysis['overdue_rfis']),
                'items': rfi_analysis['overdue_rfis']
            })
        
        # Submittal tracking
        print("Tracking submittals...")
        submittal_tracking = self.track_submittal_approvals(project_id)
        dashboard['submittal_tracking'] = submittal_tracking
        
        # Change order analysis
        print("Analyzing change orders...")
        co_analysis = self.analyze_change_order_trends(project_id)
        dashboard['change_order_analysis'] = co_analysis
        if co_analysis['high_impact']:
            dashboard['alerts'].append({
                'type': 'HIGH_IMPACT_CHANGE_ORDERS',
                'items': co_analysis['high_impact']
            })
        
        # Procurement status
        print("Analyzing procurement...")
        procurement = self.analyze_procurement_status(project_id)
        dashboard['procurement_status'] = procurement
        
        # Calculate key metrics
        dashboard['metrics'] = {
            'document_approval_rate': (
                len(doc_review['approved']) / len(doc_review['total_documents']) * 100 
                if doc_review['total_documents'] > 0 else 0
            ),
            'rfi_closure_rate': (
                rfi_analysis['closed_rfis'] / rfi_analysis['total_rfis'] * 100
                if rfi_analysis['total_rfis'] > 0 else 0
            ),
            'submittal_approval_rate': (
                len(submittal_tracking['approved']) / submittal_tracking['total_submittals'] * 100
                if submittal_tracking['total_submittals'] > 0 else 0
            ),
            'change_order_impact_percent': (
                co_analysis['total_value'] / project_info.get('contract_value', 1) * 100
                if 'project_info' in locals() else 0
            ),
            'total_committed_funds': procurement['total_committed']
        }
        
        # Save dashboard
        with open(output_path / 'dashboard.json', 'w') as f:
            json.dump(dashboard, f, indent=2)
        
        # Generate summary report
        self._generate_summary_report(dashboard, output_path)
        
        print(f"\n✅ Dashboard generated: {output_path}")
        print("\n🤖 Ready for Claude Code analysis!")
        print(f"   Run: claude 'Analyze the project dashboard in {output_path}'")
        
        return dashboard
    
    def _generate_summary_report(self, dashboard: Dict, output_path: Path):
        """Generate human-readable summary report"""
        report = []
        report.append("# COMMERCIAL PROJECT DASHBOARD SUMMARY")
        report.append(f"Generated: {dashboard['generated_at']}")
        report.append("\n## PROJECT OVERVIEW")
        
        if 'project_info' in dashboard:
            info = dashboard['project_info']
            report.append(f"- Name: {info.get('name')}")
            report.append(f"- Number: {info.get('project_number')}")
            report.append(f"- Status: {info.get('status')}")
        
        report.append("\n## KEY METRICS")
        metrics = dashboard.get('metrics', {})
        report.append(f"- Document Approval Rate: {metrics.get('document_approval_rate', 0):.1f}%")
        report.append(f"- RFI Closure Rate: {metrics.get('rfi_closure_rate', 0):.1f}%")
        report.append(f"- Submittal Approval Rate: {metrics.get('submittal_approval_rate', 0):.1f}%")
        report.append(f"- Change Order Impact: {metrics.get('change_order_impact_percent', 0):.1f}%")
        report.append(f"- Total Committed Funds: ${metrics.get('total_committed_funds', 0):,.2f}")
        
        report.append("\n## ALERTS & ISSUES")
        for alert in dashboard.get('alerts', []):
            report.append(f"\n### ⚠️ {alert['type'].replace('_', ' ').title()}")
            if 'count' in alert:
                report.append(f"Count: {alert['count']}")
            if 'message' in alert:
                report.append(f"Message: {alert['message']}")
            if 'items' in alert:
                for item in alert['items'][:5]:  # Show top 5
                    report.append(f"  - {item}")
        
        report.append("\n## RFI ANALYSIS")
        rfi = dashboard.get('rfi_analysis', {})
        report.append(f"- Total RFIs: {rfi.get('total_rfis', 0)}")
        report.append(f"- Open RFIs: {rfi.get('open_rfis', 0)}")
        report.append(f"- Average Response Time: {rfi.get('avg_response_days', 0):.1f} days")
        report.append(f"- Overdue RFIs: {len(rfi.get('overdue_rfis', []))}")
        
        report.append("\n## SUBMITTAL STATUS")
        sub = dashboard.get('submittal_tracking', {})
        report.append(f"- Total Submittals: {sub.get('total_submittals', 0)}")
        report.append(f"- Pending Approval: {len(sub.get('pending_approval', []))}")
        report.append(f"- Approved: {len(sub.get('approved', []))}")
        report.append(f"- Rejected: {len(sub.get('rejected', []))}")
        
        report.append("\n## CHANGE ORDER IMPACT")
        co = dashboard.get('change_order_analysis', {})
        report.append(f"- Total Change Orders: {co.get('total_count', 0)}")
        report.append(f"- Total Value: ${co.get('total_value', 0):,.2f}")
        report.append(f"- High Impact (>$10k): {len(co.get('high_impact', []))}")
        
        # Write report
        with open(output_path / 'summary_report.md', 'w') as f:
            f.write('\n'.join(report))
        
        print("✓ Summary report generated")


# Extension function to add to main CLI
def add_commercial_commands(parser_subparsers):
    """Add commercial construction specific commands to CLI"""
    
    # Dashboard command
    dashboard_parser = parser_subparsers.add_parser(
        'dashboard', 
        help='Generate comprehensive project dashboard for commercial projects'
    )
    dashboard_parser.add_argument('--project-id', required=True, help='Project ID')
    dashboard_parser.add_argument('--output-dir', default='project_dashboard', help='Output directory')
    
    # Change orders command
    co_parser = parser_subparsers.add_parser('change-orders', help='Change order operations')
    co_parser.add_argument('--project-id', required=True, help='Project ID')
    co_parser.add_argument('--analyze', action='store_true', help='Analyze trends and impacts')
    
    # Work orders command
    wo_parser = parser_subparsers.add_parser('work-orders', help='Work order operations')
    wo_parser.add_argument('--project-id', required=True, help='Project ID')
    
    # Purchase orders command
    po_parser = parser_subparsers.add_parser('purchase-orders', help='Purchase order operations')
    po_parser.add_argument('--project-id', required=True, help='Project ID')
    po_parser.add_argument('--analyze', action='store_true', help='Analyze procurement status')
    
    # Document review command
    review_parser = parser_subparsers.add_parser('doc-review', help='Track document review status')
    review_parser.add_argument('--project-id', required=True, help='Project ID')
    
    # RFI analysis command
    rfi_analysis_parser = parser_subparsers.add_parser('rfi-analysis', help='Analyze RFI response times')
    rfi_analysis_parser.add_argument('--project-id', required=True, help='Project ID')
    
    # Submittal tracking command
    submittal_track_parser = parser_subparsers.add_parser('submittal-track', help='Track submittal approvals')
    submittal_track_parser.add_argument('--project-id', required=True, help='Project ID')


if __name__ == '__main__':
    print("Commercial Construction Module for Procore CLI")
    print("Import this module into procore-cli.py for enhanced functionality")