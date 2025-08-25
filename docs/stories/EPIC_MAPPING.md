# Epic Mapping: Requirements & Vision vs Implementation

## Overview
This document maps the relationship between Epic 1 (Requirements & Vision) and Epic 2A (Implementation) stories. Epic 1 serves as the high-level requirements reference, while Epic 2A contains the detailed implementation stories.

## 📋 **Epic 1: Requirements & Vision**
**Purpose**: High-level project requirements, architecture guidance, and stakeholder communication  
**Status**: Reference documentation (not for active development)  
**Audience**: Product owners, architects, stakeholders, requirements reference

## 🚀 **Epic 2A: Implementation Stories**
**Purpose**: Detailed development requirements, technical specifications, and implementation guidance  
**Status**: Active development stories  
**Audience**: Developers, QA teams, implementation teams

---

## 🔗 **Story Mapping Matrix**

| Epic 1 Story | Epic 2A Story | Status | Purpose |
|--------------|---------------|---------|---------|
| **1.1: Calendar Violations Detection** | **2.1: Calendar Violations Detection** | ✅ Done | Requirements → Implementation |
| **1.2: Persist Calendar Violations** | **2.2: Persist Violations** | ✅ Done | Requirements → Implementation |
| **1.3: Repair Isotonic Upward** | **2.3: Isotonic Upward Repair** | ✅ Done | Requirements → Implementation |
| **1.4: Persist Repaired Volatilities** | **2.4: Persist Repaired Vols** | ✅ Done | Requirements → Implementation |
| **1.5: Calendar Penalty Scoring** | **2.5: Calendar Penalty Scoring** | ✅ Done | Requirements → Implementation |
| **1.6: Confidence Integration** | **2.6: Confidence Integration** | ✅ Done | Requirements → Implementation |
| **1.7: KPI Additions** | **2.7: Calendar KPI Additions** | ✅ Done | Requirements → Implementation |
| **1.8: Violations API** | **2.8: Violations API Endpoint** | ✅ Done | Requirements → Implementation |
| **1.9: Snapshot Adoption Flag** | **2.9: Snapshot Adoption Flag** | ✅ Done | Requirements → Implementation |
| **1.10: Audit Logging Repairs** | **2.10: Audit Logging Repairs** | ✅ Done | Requirements → Implementation |
| **1.11: Feature Flags and Modes** | **2.11: Feature Flags and Modes** | ✅ Done | Requirements → Implementation |
| **1.12: Backtest Detection Tool** | **2.12: Backtest Detection Tool** | ✅ Done | Requirements → Implementation |

---

## 🔗 **Epic 3 Story Mapping Matrix**

| Epic 3 Story | Status | Priority | Timeline | Purpose |
|--------------|---------|----------|----------|---------|
| **3.1: Champion Selection UI Panel** | 🔄 Draft | MEDIUM | Week 3, Days 18-19 | UI for model champion selection and comparison |
| **3.2: Arbitrage Monitoring Dashboard** | 🔄 Draft | MEDIUM | Week 3, Days 18-19 | Dashboard for arbitrage violation monitoring |
| **3.3: Governance Alert Management** | 🔄 Draft | MEDIUM | Week 3, Days 18-19 | Alert management and governance controls |
| **3.4: Performance Metrics Display** | 🔄 Draft | MEDIUM | Week 3, Days 18-19 | KPI and performance metrics visualization |
| **3.5: User Settings & Configuration** | 🔄 Draft | MEDIUM | Week 3, Days 18-19 | User preferences and system configuration UI |

---

## 🔗 **Epic 4 Story Mapping Matrix**

| Epic 4 Story | Status | Priority | Timeline | Purpose |
|--------------|---------|----------|----------|---------|
| **4.1: Mock Data Generation & Integration** | ✅ Complete | HIGH - ASAP | Week 1, Days 1-2 | Generate realistic mock data for demo |
| **4.2: SABR Model Implementation & Testing** | ✅ Complete | HIGH - ASAP | Week 1, Days 3-4 | Working SABR calibration with mock data |
| **4.3: SSVI Model Implementation & Testing** | ✅ Complete | HIGH - ASAP | Week 1, Days 5-7 | Working SSVI calibration with mock data |
| **4.4: Basic Ensemble Blending System** | 🔄 Draft | MEDIUM | Week 2, Days 8-10 | Basic blending of SABR and SSVI models |
| **4.5: Model Comparison Dashboard** | 🔄 Draft | MEDIUM | Week 2, Days 11-12 | Side-by-side SABR vs SSVI vs Ensemble view |
| **4.6: Governance & Alert Dashboard** | 🔄 Draft | MEDIUM | Week 2, Days 13-14 | Arbitrage monitoring and alert management |
| **4.7: Demo UI & Professional Interface** | 🔄 Draft | HIGH | Week 3, Days 15-17 | Broker-ready professional interface |

---

## 📊 **Epic Status Summary**

### **Epic 1: Requirements & Vision**
- **Total Stories**: 12
- **Status**: ✅ Complete (Reference Documentation)
- **Purpose**: Requirements foundation and architecture guidance

### **Epic 2A: Calendar No-Arbitrage Extension**
- **Total Stories**: 12
- **Status**: ✅ Complete (12/12 Done)
- **Purpose**: Implementation and development execution

### **Epic 3: Broker UI Console & Governance Dashboard**
- **Total Stories**: 5
- **Status**: 🔄 Draft (5/5 Draft)
- **Purpose**: UI components and governance dashboard for volatility analytics (depends on Epic 4 models)

### **Epic 4: Broker Vol Analytics Demo System**
- **Total Stories**: 7
- **Status**: 🚧 In Progress (3/7 Complete)
- **Purpose**: Complete volatility modeling system (SABR/SSVI models + ensemble + demo UI)

---

## 🎯 **How to Use This Mapping**

### **For Product Owners & Stakeholders**
- **Read Epic 1 stories** for high-level requirements and business value
- **Reference Epic 2A stories** for implementation status and progress
- **Use Epic 1** for project planning and stakeholder communication

### **For Developers & Implementation Teams**
- **Read Epic 1 stories** for context and requirements understanding
- **Work from Epic 2A stories** for detailed implementation guidance
- **Reference Epic 1** when clarification on business requirements is needed

### **For Architects & Technical Leads**
- **Use Epic 1 stories** for system design and architecture decisions
- **Reference Epic 2A stories** for implementation patterns and technical details
- **Maintain Epic 1** as requirements evolve and new features are planned

---

## 🔄 **Maintenance and Updates**

### **When Epic 1 Should Be Updated**
- New business requirements are identified
- Architecture decisions change
- Stakeholder priorities shift
- New epics or features are planned

### **When Epic 2A Should Be Updated**
- Implementation details change
- Technical requirements evolve
- New dependencies are identified
- Implementation status changes

### **Synchronization Rules**
- Epic 1 changes should trigger Epic 2A review
- Epic 2A implementation discoveries should inform Epic 1 updates
- Both epics should maintain consistent terminology and scope
- Cross-references should be kept up-to-date

---

## 📚 **Related Documentation**

- **PRD**: `docs/prd/phase1-calendar-extension.md`
- **Architecture**: `docs/architecture/calendar-extension-overview.md`
- **Implementation Files**: `docs/backend_*.py` (added at 16:31)
- **Story Templates**: `.bmad-core/templates/story-tmpl.yaml`

---

## 🏷️ **Story Status Legend**

- **✅ Done**: Implementation complete and verified
- **🚧 In Progress**: Implementation actively underway
- **📋 Ready**: Ready for development to begin
- **📋 Reference**: Requirements reference (Epic 1 only)
- **🔄 Draft**: Story being drafted or refined

---

*Last Updated: 2025-01-27 by Product Owner (Epic 3 restructured, Epic 4 expanded)*  
*Next Review: When Epic 4 stories are ready for implementation*
