import { Link, Route, Switch } from "wouter";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Separator } from "@/components/ui/separator";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { count, pong } from "./state";

type Bridge = { ping(): Promise<string>; increment(): Promise<number> };
declare global {
  interface Window {
    pywebview?: { api: Bridge };
  }
}

const api = () => {
  if (!window.pywebview) throw new Error("Open this page inside pywebview");
  return window.pywebview.api;
};

function Home() {
  return (
    <Card className="w-full max-w-md">
      <CardHeader>
        <CardTitle>pywebview + Preact</CardTitle>
        <CardDescription>Bridge, signals, shadcn and wouter in one window.</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        <p className="text-sm">
          ping: <Badge variant="secondary">{pong.value}</Badge> Â· count: <Badge>{count.value}</Badge>
        </p>
        <div className="flex gap-2">
          <Button onClick={async () => (pong.value = await api().ping())}>Ping</Button>
          <Button variant="outline" onClick={async () => (count.value = await api().increment())}>
            Increment
          </Button>
        </div>
        <Separator />
        <Link href="/about" className="text-sm underline">
          Go to components â†’
        </Link>
      </CardContent>
    </Card>
  );
}

function About() {
  return (
    <Card className="w-full max-w-2xl">
      <CardHeader>
        <CardTitle>Components</CardTitle>
        <CardDescription>A quick demo of the installed shadcn set.</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        <div className="grid gap-2">
          <Label htmlFor="name">Name</Label>
          <Input id="name" placeholder="type anything" />
        </div>
        <Tabs defaultValue="table">
          <TabsList>
            <TabsTrigger value="table">Table</TabsTrigger>
            <TabsTrigger value="misc">Select + menu</TabsTrigger>
          </TabsList>
          <TabsContent value="table">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Key</TableHead>
                  <TableHead>Value</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                <TableRow>
                  <TableCell>bridge</TableCell>
                  <TableCell>{pong.value}</TableCell>
                </TableRow>
                <TableRow>
                  <TableCell>count</TableCell>
                  <TableCell>{count.value}</TableCell>
                </TableRow>
              </TableBody>
            </Table>
          </TabsContent>
          <TabsContent value="misc" className="flex flex-wrap items-center gap-2">
            <Select>
              <SelectTrigger className="w-40">
                <SelectValue placeholder="Pick one" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="a">Alpha</SelectItem>
                <SelectItem value="b">Beta</SelectItem>
              </SelectContent>
            </Select>
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="outline">Menu</Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent>
                <DropdownMenuLabel>Actions</DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem>First action</DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
            <Dialog>
              <DialogTrigger asChild>
                <Button variant="secondary">Open dialog</Button>
              </DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>Dialog works</DialogTitle>
                </DialogHeader>
                <p className="text-sm text-muted-foreground">Hash routing keeps this on one page.</p>
              </DialogContent>
            </Dialog>
          </TabsContent>
        </Tabs>
        <Link href="/" className="text-sm underline">
          â† Back to bridge
        </Link>
      </CardContent>
    </Card>
  );
}

export default function App() {
  return (
    <main className="min-h-screen grid place-items-center bg-neutral-50 p-6 text-neutral-900">
      <Switch>
        <Route path="/" component={Home} />
        <Route path="/about" component={About} />
      </Switch>
    </main>
  );
}

