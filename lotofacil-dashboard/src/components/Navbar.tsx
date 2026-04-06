"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Sheet, SheetContent, SheetTrigger } from "@/components/ui/sheet";
import { Menu, BarChart2, TrendingUp, ListChecks, ShieldAlert, Info } from "lucide-react";
import { ModeToggle } from "@/components/mode-toggle"; // Assuming you have this from shadcn/ui setup

const navItems = [
  { href: "/", label: "Resumo Geral", icon: BarChart2 },
  { href: "/analises", label: "Análises Estatísticas", icon: TrendingUp },
  { href: "/previsoes", label: "Previsões e Jogos", icon: ListChecks },
  { href: "/risco", label: "Análise de Risco", icon: ShieldAlert },
  { href: "/sobre", label: "Sobre", icon: Info },
];

export function Navbar() {
  const pathname = usePathname();

  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container flex h-16 items-center justify-between">
        <Link href="/" className="mr-6 flex items-center space-x-2">
          <BarChart2 className="h-6 w-6" />
          <span className="font-bold sm:inline-block">
            Lotofácil Dashboard
          </span>
        </Link>

        {/* Desktop Navigation */}
        <nav className="hidden md:flex gap-1">
          {navItems.map((item) => (
            <Button
              key={item.href}
              variant={pathname === item.href ? "secondary" : "ghost"}
              asChild
              size="sm"
            >
              <Link href={item.href}>
                <item.icon className="mr-2 h-4 w-4" />
                {item.label}
              </Link>
            </Button>
          ))}
        </nav>

        <div className="flex items-center gap-2">
            <ModeToggle />
            {/* Mobile Navigation */}
            <div className="md:hidden">
            <Sheet>
                <SheetTrigger asChild>
                <Button variant="outline" size="icon">
                    <Menu className="h-5 w-5" />
                    <span className="sr-only">Abrir menu</span>
                </Button>
                </SheetTrigger>
                <SheetContent side="right">
                <nav className="grid gap-4 py-6">
                    {navItems.map((item) => (
                    <Link
                        key={item.href}
                        href={item.href}
                        className={`flex items-center space-x-3 rounded-md p-3 hover:bg-accent hover:text-accent-foreground ${
                        pathname === item.href
                            ? "bg-accent text-accent-foreground"
                            : "text-muted-foreground"
                        }`}
                    >
                        <item.icon className="h-5 w-5" />
                        <span>{item.label}</span>
                    </Link>
                    ))}
                </nav>
                </SheetContent>
            </Sheet>
            </div>
        </div>
      </div>
    </header>
  );
}

