/**
 * Example: Calendar Violations Dashboard with Shadcn/UI Components
 * 
 * This example demonstrates how the enhanced FastAPI responses are optimized
 * for consumption by Shadcn/UI components, providing a complete dashboard
 * for calendar no-arbitrage violation monitoring.
 */

import { useState, useEffect } from 'react';
import {
    Table,
    TableBody,
    TableCaption,
    TableCell,
    TableHead,
    TableHeader,
    TableRow,
} from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { AlertCircle, TrendingUp, Activity, Clock } from "lucide-react";
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

// TypeScript interfaces matching the FastAPI response models
interface ViolationSeverity {
    level: 'info' | 'warn' | 'severe';
    label: string;
    variant: 'default' | 'secondary' | 'destructive' | 'outline';
    color: string;
}

interface ViolationDetail {
    id: number;
    node_key: string;
    earlier_expiry: string;
    later_expiry: string;
    violation_tv: number;
    violation_pct: number;
    severity: ViolationSeverity;
    detected_ts: string;
    repaired: boolean;
    adjustment_vol_bp?: number;
    violation_display: string;
    time_ago: string;
    expiry_pair: string;
}

interface ViolationStats {
    total_violations: number;
    by_severity: Record<string, number>;
    by_node: Record<string, number>;
    avg_violation_pct: number;
    repair_rate: number;
    severity_chart_data: Array<{ severity: string, count: number, fill: string }>;
    node_chart_data: Array<{ node: string, count: number }>;
    timeline_data: Array<{ date: string, violations: number }>;
}

interface ViolationsResponse {
    as_of: string;
    currency: string;
    tenor?: string;
    enabled: boolean;
    mode: string;
    violations: ViolationDetail[];
    stats: ViolationStats;
    has_violations: boolean;
    has_severe: boolean;
    total_count: number;
    alert_level: 'info' | 'warning' | 'error';
    alert_message: string;
}

interface CalendarStatusResponse {
    enabled: boolean;
    mode: string;
    last_detection?: string;
    health_status: 'healthy' | 'warning' | 'error';
    health_message: string;
}

const CalendarViolationsDashboard: React.FC = () => {
    const [violations, setViolations] = useState<ViolationsResponse | null>(null);
    const [status, setStatus] = useState<CalendarStatusResponse | null>(null);
    const [selectedCurrency, setSelectedCurrency] = useState<string>('EUR');
    const [selectedTenor, setSelectedTenor] = useState<string>('');
    const [selectedSeverity, setSelectedSeverity] = useState<string>('');
    const [loading, setLoading] = useState<boolean>(true);

    // Fetch data from the enhanced FastAPI endpoints
    const fetchViolations = async () => {
        setLoading(true);
        try {
            const params = new URLSearchParams({
                ccy: selectedCurrency,
                ...(selectedTenor && { tenor: selectedTenor }),
                ...(selectedSeverity && { severity: selectedSeverity }),
            });

            const response = await fetch(`/api/calendar/violations?${params}`);
            const data: ViolationsResponse = await response.json();
            setViolations(data);
        } catch (error) {
            console.error('Failed to fetch violations:', error);
        } finally {
            setLoading(false);
        }
    };

    const fetchStatus = async () => {
        try {
            const response = await fetch('/api/calendar/status');
            const data: CalendarStatusResponse = await response.json();
            setStatus(data);
        } catch (error) {
            console.error('Failed to fetch status:', error);
        }
    };

    useEffect(() => {
        fetchViolations();
        fetchStatus();
    }, [selectedCurrency, selectedTenor, selectedSeverity]);

    // Auto-refresh every 30 seconds
    useEffect(() => {
        const interval = setInterval(() => {
            fetchViolations();
            fetchStatus();
        }, 30000);

        return () => clearInterval(interval);
    }, [selectedCurrency, selectedTenor, selectedSeverity]);

    if (loading || !violations || !status) {
        return <div className="flex items-center justify-center h-64">Loading...</div>;
    }

    return (
        <div className="container mx-auto p-6 space-y-6">
            {/* Header with Status */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold tracking-tight">Calendar No-Arbitrage Monitor</h1>
                    <p className="text-muted-foreground">
                        Real-time monitoring of calendar arbitrage violations across expiry structures
                    </p>
                </div>

                {/* Status Badge using API health_status */}
                <Badge
                    variant={
                        status.health_status === 'healthy' ? 'default' :
                            status.health_status === 'warning' ? 'secondary' : 'destructive'
                    }
                    className="flex items-center gap-2"
                >
                    <Activity className="h-4 w-4" />
                    {status.health_message}
                </Badge>
            </div>

            {/* Alert Component using API alert data */}
            {violations.has_violations && (
                <Alert variant={violations.alert_level === 'error' ? 'destructive' : 'default'}>
                    <AlertCircle className="h-4 w-4" />
                    <AlertTitle>
                        {violations.alert_level === 'error' ? 'Critical Violations' : 'Violations Detected'}
                    </AlertTitle>
                    <AlertDescription>{violations.alert_message}</AlertDescription>
                </Alert>
            )}

            {/* Filters */}
            <div className="flex gap-4 items-center">
                <Select value={selectedCurrency} onValueChange={setSelectedCurrency}>
                    <SelectTrigger className="w-32">
                        <SelectValue placeholder="Currency" />
                    </SelectTrigger>
                    <SelectContent>
                        <SelectItem value="EUR">EUR</SelectItem>
                        <SelectItem value="USD">USD</SelectItem>
                        <SelectItem value="GBP">GBP</SelectItem>
                    </SelectContent>
                </Select>

                <Select value={selectedTenor} onValueChange={setSelectedTenor}>
                    <SelectTrigger className="w-32">
                        <SelectValue placeholder="All Tenors" />
                    </SelectTrigger>
                    <SelectContent>
                        <SelectItem value="">All Tenors</SelectItem>
                        <SelectItem value="2Y">2Y</SelectItem>
                        <SelectItem value="5Y">5Y</SelectItem>
                        <SelectItem value="10Y">10Y</SelectItem>
                    </SelectContent>
                </Select>

                <Select value={selectedSeverity} onValueChange={setSelectedSeverity}>
                    <SelectTrigger className="w-32">
                        <SelectValue placeholder="All Severities" />
                    </SelectTrigger>
                    <SelectContent>
                        <SelectItem value="">All</SelectItem>
                        <SelectItem value="severe">Severe</SelectItem>
                        <SelectItem value="warn">Warning</SelectItem>
                        <SelectItem value="info">Info</SelectItem>
                    </SelectContent>
                </Select>

                <Button onClick={fetchViolations} variant="outline">
                    Refresh
                </Button>
            </div>

            {/* Metrics Cards using API stats */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <Card>
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Total Violations</CardTitle>
                        <AlertCircle className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{violations.stats.total_violations}</div>
                        <p className="text-xs text-muted-foreground">
                            Across all {selectedCurrency} {selectedTenor || 'tenors'}
                        </p>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Severe Count</CardTitle>
                        <TrendingUp className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold text-red-600">
                            {violations.stats.by_severity.severe || 0}
                        </div>
                        <p className="text-xs text-muted-foreground">
                            Require immediate attention
                        </p>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Avg Violation</CardTitle>
                        <Activity className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">
                            {(violations.stats.avg_violation_pct * 100).toFixed(2)}%
                        </div>
                        <p className="text-xs text-muted-foreground">
                            Average violation magnitude
                        </p>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Repair Rate</CardTitle>
                        <Clock className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold text-green-600">
                            {violations.stats.repair_rate.toFixed(1)}%
                        </div>
                        <p className="text-xs text-muted-foreground">
                            Successfully repaired
                        </p>
                    </CardContent>
                </Card>
            </div>

            {/* Charts using API chart data */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <Card>
                    <CardHeader>
                        <CardTitle>Violations by Severity</CardTitle>
                        <CardDescription>Distribution of violation severity levels</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <ResponsiveContainer width="100%" height={300}>
                            <PieChart>
                                <Pie
                                    data={violations.stats.severity_chart_data}
                                    cx="50%"
                                    cy="50%"
                                    labelLine={false}
                                    label={({ severity, count }) => `${severity}: ${count}`}
                                    outerRadius={80}
                                    fill="#8884d8"
                                    dataKey="count"
                                >
                                    {violations.stats.severity_chart_data.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={entry.fill} />
                                    ))}
                                </Pie>
                                <Tooltip />
                            </PieChart>
                        </ResponsiveContainer>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader>
                        <CardTitle>Violations by Node</CardTitle>
                        <CardDescription>Distribution across delta node types</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <ResponsiveContainer width="100%" height={300}>
                            <BarChart data={violations.stats.node_chart_data}>
                                <CartesianGrid strokeDasharray="3 3" />
                                <XAxis dataKey="node" />
                                <YAxis />
                                <Tooltip />
                                <Bar dataKey="count" fill="#8884d8" />
                            </BarChart>
                        </ResponsiveContainer>
                    </CardContent>
                </Card>
            </div>

            {/* Violations Table using API violation details */}
            <Card>
                <CardHeader>
                    <CardTitle>Violation Details</CardTitle>
                    <CardDescription>
                        {violations.total_count} total violations found
                        {violations.tenor && ` for ${violations.tenor}`}
                    </CardDescription>
                </CardHeader>
                <CardContent>
                    <Table>
                        <TableCaption>
                            Calendar arbitrage violations for {violations.currency}
                            {violations.tenor && ` ${violations.tenor}`}
                        </TableCaption>
                        <TableHeader>
                            <TableRow>
                                <TableHead>Node</TableHead>
                                <TableHead>Expiry Pair</TableHead>
                                <TableHead>Severity</TableHead>
                                <TableHead>Violation</TableHead>
                                <TableHead>Detected</TableHead>
                                <TableHead>Status</TableHead>
                            </TableRow>
                        </TableHeader>
                        <TableBody>
                            {violations.violations.map((violation) => (
                                <TableRow key={violation.id}>
                                    <TableCell className="font-medium">{violation.node_key}</TableCell>
                                    <TableCell>{violation.expiry_pair}</TableCell>
                                    <TableCell>
                                        {/* Badge component using API severity data */}
                                        <Badge variant={violation.severity.variant as any}>
                                            {violation.severity.label}
                                        </Badge>
                                    </TableCell>
                                    <TableCell>{violation.violation_display}</TableCell>
                                    <TableCell>{violation.time_ago}</TableCell>
                                    <TableCell>
                                        <Badge variant={violation.repaired ? 'default' : 'secondary'}>
                                            {violation.repaired ? 'Repaired' : 'Active'}
                                        </Badge>
                                        {violation.adjustment_vol_bp && (
                                            <span className="text-xs text-muted-foreground ml-2">
                                                (+{violation.adjustment_vol_bp.toFixed(1)}bp)
                                            </span>
                                        )}
                                    </TableCell>
                                </TableRow>
                            ))}
                        </TableBody>
                    </Table>
                </CardContent>
            </Card>
        </div>
    );
};

export default CalendarViolationsDashboard;
